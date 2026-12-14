import os, textwrap

p = "app/src/main/java/com/maya/handsfree/MainActivity.kt"
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, "w", encoding="utf-8") as f:
    f.write(textwrap.dedent(r"""
    package com.maya.handsfree

    import android.Manifest
    import android.content.Intent
    import android.content.pm.PackageManager
    import android.content.res.ColorStateList
    import android.graphics.Color
    import android.net.Uri
    import android.os.Bundle
    import android.os.Handler
    import android.os.Looper
    import android.provider.ContactsContract
    import android.provider.MediaStore
    import android.provider.Settings
    import android.speech.RecognitionListener
    import android.speech.RecognizerIntent
    import android.speech.SpeechRecognizer
    import android.speech.tts.TextToSpeech
    import android.speech.tts.UtteranceProgressListener
    import android.speech.tts.Voice
    import android.widget.*
    import androidx.appcompat.app.AppCompatActivity
    import androidx.core.app.ActivityCompat
    import androidx.core.content.ContextCompat
    import kotlinx.coroutines.*
    import okhttp3.MediaType.Companion.toMediaType
    import okhttp3.OkHttpClient
    import okhttp3.Request
    import okhttp3.RequestBody.Companion.toRequestBody
    import org.json.JSONArray
    import org.json.JSONObject
    import java.net.URLEncoder
    import java.util.Locale

    class MainActivity : AppCompatActivity(), TextToSpeech.OnInitListener {
        private lateinit var etApiKey: EditText
        private lateinit var tvStatus: TextView
        private lateinit var micLevelBar: ProgressBar
        private lateinit var btnToggleMaya: Button
        private lateinit var tvTranscript: TextView
        private var sr: SpeechRecognizer? = null
        private var tts: TextToSpeech? = null
        private var active = false
        private var speaking = false
        private val handler = Handler(Looper.getMainLooper())
        private val client = OkHttpClient()

        override fun onCreate(savedInstanceState: Bundle?) {
            super.onCreate(savedInstanceState)
            setContentView(R.layout.activity_main)
            etApiKey = findViewById(R.id.etApiKey)
            tvStatus = findViewById(R.id.tvStatus)
            micLevelBar = findViewById(R.id.micLevelBar)
            btnToggleMaya = findViewById(R.id.btnToggleMaya)
            tvTranscript = findViewById(R.id.tvTranscript)
            tts = TextToSpeech(this, this, "com.google.android.tts")

            val prefs = getSharedPreferences("maya", MODE_PRIVATE)
            etApiKey.setText(prefs.getString("key", ""))
            findViewById<Button>(R.id.btnSaveKey).setOnClickListener {
                prefs.edit().putString("key", etApiKey.text.toString().trim()).apply()
                Toast.makeText(this, "API Key Saved", Toast.LENGTH_SHORT).show()
            }
            findViewById<Button>(R.id.btnAccessibility).setOnClickListener {
                startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS))
            }
            btnToggleMaya.setOnClickListener {
                if (!active) startCheck() else stopMaya()
            }
        }

        private fun startCheck() {
            val perms = arrayOf(Manifest.permission.RECORD_AUDIO, Manifest.permission.READ_CONTACTS, Manifest.permission.CALL_PHONE)
            val miss = perms.filter { ContextCompat.checkSelfPermission(this, it) != PackageManager.PERMISSION_GRANTED }
            if (miss.isNotEmpty()) ActivityCompat.requestPermissions(this, miss.toTypedArray(), 101)
            else startMaya()
        }

        override fun onRequestPermissionsResult(req: Int, p: Array<out String>, res: IntArray) {
            super.onRequestPermissionsResult(req, p, res)
            if (req == 101 && ContextCompat.checkSelfPermission(this, Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) startMaya()
        }

        private fun startMaya() {
            active = true
            btnToggleMaya.text = "🛑 माया बंद करें"
            btnToggleMaya.backgroundTintList = ColorStateList.valueOf(Color.parseColor("#DC2626"))
            tvTranscript.text = ""
            say("नमस्ते, मैं माया हूँ। बताइए क्या करना है?")
        }

        private fun stopMaya() {
            active = false; speaking = false
            btnToggleMaya.text = "🎙️ माया शुरू करें"
            btnToggleMaya.backgroundTintList = ColorStateList.valueOf(Color.parseColor("#0EA5E9"))
            tvStatus.text = "स्थिति: बंद है"
            micLevelBar.progress = 0
            sr?.destroy(); sr = null; tts?.stop()
        }

        private fun listen() {
            if (!active || speaking) return
            handler.post {
                try {
                    sr?.destroy()
                    sr = SpeechRecognizer.createSpeechRecognizer(this)
                    sr?.setRecognitionListener(object : RecognitionListener {
                        override fun onReadyForSpeech(b: Bundle?) { tvStatus.text = "स्थिति: सुन रही हूँ..." }
                        override fun onBeginningOfSpeech() {}
                        override fun onRmsChanged(db: Float) { micLevelBar.progress = ((db + 2f) * 8f).toInt().coerceIn(0, 100) }
                        override fun onBufferReceived(b: ByteArray?) {}
                        override fun onEndOfSpeech() { micLevelBar.progress = 0 }
                        override fun onError(e: Int) { if (active && !speaking) handler.postDelayed({ listen() }, 400) }
                        override fun onPartialResults(b: Bundle?) {}
                        override fun onEvent(t: Int, b: Bundle?) {}
                        override fun onResults(b: Bundle?) {
                            val txt = b?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)?.firstOrNull()?.trim() ?: ""
                            if (txt.isNotBlank()) { log("आप: $txt"); process(txt) }
                            else if (active && !speaking) handler.postDelayed({ listen() }, 300)
                        }
                    })
                    val i = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
                        putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                        putExtra(RecognizerIntent.EXTRA_LANGUAGE, "hi-IN")
                    }
                    sr?.startListening(i)
                } catch (_: Exception) { handler.postDelayed({ listen() }, 1000) }
            }
        }

        private fun openPkg(pkg: String, label: String): Boolean {
            val intent = packageManager.getLaunchIntentForPackage(pkg) ?: return false
            startActivity(intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
            reply("$label खोल दिया है।")
            return true
        }

        private fun process(raw: String) {
            val t = raw.lowercase()
            val acc = MayaAccessibilityService.instance

            if (t.contains("वापस") || t.contains("बैक") || t.contains("back")) {
                if (acc == null) return reply("कृपया पहले स्क्रीन कंट्रोल चालू करें।")
                acc.goBack(); return reply("वापस जा रही हूँ।")
            }
            if (t.contains("होम") || t.contains("home")) {
                if (acc == null) return reply("कृपया पहले स्क्रीन कंट्रोल चालू करें।")
                acc.goHome(); return reply("होम स्क्रीन पर आ गए हैं।")
            }
            if (t.contains("नीचे") || t.contains("scroll down")) {
                if (acc == null) return reply("कृपया पहले स्क्रीन कंट्रोल चालू करें।")
                acc.scroll(true); return reply("नीचे स्क्रॉल कर दिया है।")
            }
            if (t.contains("ऊपर") || t.contains("scroll up")) {
                if (acc == null) return reply("कृपया पहले स्क्रीन कंट्रोल चालू करें।")
                acc.scroll(false); return reply("ऊपर स्क्रॉल कर दिया है।")
            }
            if (t.contains("क्लिक") || t.contains("टच") || t.contains("दबाओ") || t.contains("click") || t.contains("tap")) {
                if (acc == null) return reply("क्लिक करने के लिए पहले स्क्रीन कंट्रोल चालू करें।")
                val target = raw.replace(Regex("(?i)माया|पर|को|क्लिक|टच|दबाओ|करो|करें|click|tap|on|ओं|एप|app|एंड|ओपन|इट|open|it"), "").trim()
                if (target.contains("यूट्यूब") || target.contains("युटुब") || target.contains("youtube")) {
                    if (openPkg("com.google.android.youtube", "यूट्यूब")) return
                }
                if (acc.clickText(target)) return reply("$target पर क्लिक कर दिया है।")
                return reply("स्क्रीन पर $target नहीं दिखा।")
            }

            if (t.contains("सॉन्ग") || t.contains("गाना") || t.contains("गाने") || t.contains("song") || t.contains("बजाओ")) {
                val q = URLEncoder.encode(raw.replace(Regex("(?i)माया|चलाओ|बजाओ|सुनाओ|play"), "").trim().ifBlank { "hindi song" }, "UTF-8")
                startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://www.youtube.com/results?search_query=$q")).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                return reply("यूट्यूब पर गाना चला रही हूँ।")
            }

            if (t.contains("कॉल") || t.contains("फोन") || t.contains("call")) {
                val name = raw.replace(Regex("(?i)माया|को|कॉल|फोन|लगाओ|लगाएं|करो|करें|call"), "").trim()
                val num = findPhone(name)
                if (num != null) {
                    val act = if (ContextCompat.checkSelfPermission(this, Manifest.permission.CALL_PHONE) == PackageManager.PERMISSION_GRANTED) Intent.ACTION_CALL else Intent.ACTION_DIAL
                    startActivity(Intent(act, Uri.parse("tel:${num.replace(Regex("[^+0-9]"), "")}")).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                    return reply("$name को कॉल लगा रही हूँ।")
                }
                return reply("कॉन्टैक्ट्स में $name नहीं मिला।")
            }

            if (t.contains("खोल") || t.contains("ओपन") || t.contains("ऑन") || t.contains("चला") || t.contains("open")) {
                if (t.contains("यूट्यूब") || t.contains("युटुब") || t.contains("youtube")) {
                    if (openPkg("com.google.android.youtube", "यूट्यूब")) return
                }
                if (t.contains("व्हाट्सएप") || t.contains("whatsapp")) {
                    if (openPkg("com.whatsapp", "व्हाट्सएप")) return
                }
                if (t.contains("कैमरा") || t.contains("camera")) {
                    startActivity(Intent(MediaStore.INTENT_ACTION_STILL_IMAGE_CAMERA).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                    return reply("कैमरा खोल दिया है।")
                }
                if (t.contains("क्रोम") || t.contains("chrome")) {
                    if (openPkg("com.android.chrome", "क्रोम")) return
                }
                if (t.contains("मैप्स") || t.contains("maps")) {
                    if (openPkg("com.google.android.apps.maps", "मैप्स")) return
                }
                if (t.contains("सेटिंग") || t.contains("settings")) {
                    startActivity(Intent(Settings.ACTION_SETTINGS).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                    return reply("सेटिंग खोल दी है।")
                }
                val q = raw.replace(Regex("(?i)माया|खोलो|खोलें|ओपन|ऑन|चलाओ|करो|करें|open|on|app|ऐप|एप"), "").trim()
                for (app in packageManager.getInstalledApplications(0)) {
                    val lbl = packageManager.getApplicationLabel(app).toString()
                    if (lbl.contains(q, true) || app.packageName.contains(q, true)) {
                        packageManager.getLaunchIntentForPackage(app.packageName)?.let {
                            startActivity(it.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                            return reply("$lbl खोल दिया है।")
                        }
                    }
                }
                return reply("$q ऐप नहीं मिला।")
            }

            val key = etApiKey.text.toString().trim()
            if (key.isBlank()) return reply("कृपया ऊपर अपनी Gemini API Key डालकर Save करें।")
            tvStatus.text = "स्थिति: सोच रही हूँ..."
            CoroutineScope(Dispatchers.IO).launch {
                val ans = askGemini(key, raw)
                withContext(Dispatchers.Main) { reply(ans) }
            }
        }

        private fun findPhone(name: String): String? {
            if (ContextCompat.checkSelfPermission(this, Manifest.permission.READ_CONTACTS) != PackageManager.PERMISSION_GRANTED) return null
            val q = name.lowercase().trim()
            contentResolver.query(ContactsContract.CommonDataKinds.Phone.CONTENT_URI, arrayOf(ContactsContract.CommonDataKinds.Phone.DISPLAY_NAME, ContactsContract.CommonDataKinds.Phone.NUMBER), null, null, null)?.use { c ->
                while (c.moveToNext()) {
                    val disp = c.getString(0)?.lowercase() ?: ""
                    if (disp.contains(q) || (q.contains("स्वीटी") && disp.contains("sweety"))) return c.getString(1)
                }
            }
            return null
        }

        private fun askGemini(key: String, q: String): String = try {
            val url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key=$key"
            val body = JSONObject().put("contents", JSONArray().put(JSONObject().put("parts", JSONArray().put(JSONObject().put("text", "तुम माया हो, एक प्यारी और मधुर हिंदी महिला सहायक। सिर्फ सामान्य सवाल का 2 वाक्यों में छोटा और अपनापन भरा जवाब दो। यह मत कहो कि मैंने कोई ऐप खोला या गाना चलाया: $q")))))
            val req = Request.Builder().url(url).post(body.toString().toRequestBody("application/json".toMediaType())).build()
            client.newCall(req).execute().use { r ->
                if (!r.isSuccessful) "सर्वर त्रुटि (${r.code})"
                else JSONObject(r.body!!.string()).getJSONArray("candidates").getJSONObject(0).getJSONObject("content").getJSONArray("parts").getJSONObject(0).getString("text").replace("*", "").trim()
            }
        } catch (e: Exception) { "इंटरनेट त्रुटि: ${e.localizedMessage}" }

        private fun reply(msg: String) { log("माया: $msg"); say(msg) }
        private fun say(msg: String) { if (!active) return; speaking = true; tvStatus.text = "स्थिति: बोल रही हूँ..."; tts?.speak(msg, TextToSpeech.QUEUE_FLUSH, null, "M") }
        private fun log(s: String) { tvTranscript.text = "${tvTranscript.text}\n\n$s".trim() }

        private fun pickMayaVoice() {
            try {
                val hiVoices = tts?.voices?.filter { it.locale.language == "hi" } ?: return
                val best = hiVoices.firstOrNull { it.name.contains("hia", true) || it.name.contains("hid", true) }
                    ?: hiVoices.firstOrNull { it.name.contains("female", true) && !it.isNetworkConnectionRequired }
                    ?: hiVoices.firstOrNull { it.quality >= Voice.QUALITY_HIGH }
                    ?: hiVoices.firstOrNull()
                best?.let { tts?.voice = it }
            } catch (_: Exception) {}
        }

        override fun onInit(s: Int) {
            if (s == TextToSpeech.SUCCESS) {
                tts?.language = Locale("hi", "IN")
                pickMayaVoice()
                tts?.setPitch(1.08f)
                tts?.setSpeechRate(0.96f)
                tts?.setOnUtteranceProgressListener(object : UtteranceProgressListener() {
                    override fun onStart(u: String?) {}
                    override fun onDone(u: String?) { speaking = false; if (active) handler.postDelayed({ listen() }, 300) }
                    override fun onError(u: String?) { speaking = false; if (active) handler.postDelayed({ listen() }, 300) }
                })
            }
        }
        override fun onDestroy() { super.onDestroy(); stopMaya(); tts?.shutdown() }
    }
    """).lstrip("\n"))
print("PART 3 OK")
