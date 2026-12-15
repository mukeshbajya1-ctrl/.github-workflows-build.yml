import os, textwrap

def w(p, c):
    if os.path.dirname(p): os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(textwrap.dedent(c).lstrip("\n"))

w("app/src/main/java/com/maya/handsfree/MayaAccessibilityService.kt", r"""
package com.maya.handsfree
import android.accessibilityservice.AccessibilityService
import android.accessibilityservice.GestureDescription
import android.graphics.Path
import android.graphics.Rect
import android.os.Bundle
import android.view.accessibility.AccessibilityEvent
import android.view.accessibility.AccessibilityNodeInfo

class MayaAccessibilityService : AccessibilityService() {
    companion object { var instance: MayaAccessibilityService? = null }
    override fun onServiceConnected() { super.onServiceConnected(); instance = this }
    override fun onAccessibilityEvent(event: AccessibilityEvent?) {}
    override fun onInterrupt() {}
    override fun onDestroy() { super.onDestroy(); instance = null }
    fun goBack() = performGlobalAction(GLOBAL_ACTION_BACK)
    fun goHome() = performGlobalAction(GLOBAL_ACTION_HOME)

    fun scroll(down: Boolean) {
        val dm = resources.displayMetrics
        val x = dm.widthPixels / 2f
        val y1 = if (down) dm.heightPixels * 0.75f else dm.heightPixels * 0.25f
        val y2 = if (down) dm.heightPixels * 0.25f else dm.heightPixels * 0.75f
        val path = Path().apply { moveTo(x, y1); lineTo(x, y2) }
        dispatchGesture(GestureDescription.Builder().addStroke(GestureDescription.StrokeDescription(path, 0, 300)).build(), null, null)
    }

    fun clickText(query: String): Boolean {
        val root = rootInActiveWindow ?: return false
        return searchAndTap(root, query.trim().lowercase())
    }

    fun tapYouTubeFirstVideo() {
        val dm = resources.displayMetrics
        val p = Path().apply { moveTo(dm.widthPixels * 0.5f, dm.heightPixels * 0.33f) }
        dispatchGesture(GestureDescription.Builder().addStroke(GestureDescription.StrokeDescription(p, 0, 80)).build(), null, null)
    }

    fun clickWhatsAppSend(): Boolean {
        val root = rootInActiveWindow ?: return false
        if (searchAndTap(root, "send") || searchAndTap(root, "भेजें")) return true
        val dm = resources.displayMetrics
        val p = Path().apply { moveTo(dm.widthPixels * 0.92f, dm.heightPixels * 0.55f) }
        dispatchGesture(GestureDescription.Builder().addStroke(GestureDescription.StrokeDescription(p, 0, 80)).build(), null, null)
        return true
    }

    fun typeInFocusedBox(text: String): Boolean {
        val root = rootInActiveWindow ?: return false
        val edit = findEditText(root) ?: return false
        val args = Bundle().apply { putCharSequence(AccessibilityNodeInfo.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE, text) }
        return edit.performAction(AccessibilityNodeInfo.ACTION_SET_TEXT, args)
    }

    private fun findEditText(node: AccessibilityNodeInfo?): AccessibilityNodeInfo? {
        if (node == null) return null
        if (node.isEditable) return node
        for (i in 0 until node.childCount) {
            findEditText(node.getChild(i))?.let { return it }
        }
        return null
    }

    private fun searchAndTap(node: AccessibilityNodeInfo?, q: String): Boolean {
        if (node == null) return false
        val txt = node.text?.toString()?.lowercase() ?: ""
        val desc = node.contentDescription?.toString()?.lowercase() ?: ""
        if ((txt.contains(q) || desc.contains(q)) && q.isNotEmpty()) {
            var target: AccessibilityNodeInfo? = node
            while (target != null) {
                if (target.isClickable) return target.performAction(AccessibilityNodeInfo.ACTION_CLICK)
                target = target.parent
            }
            val r = Rect()
            node.getBoundsInScreen(r)
            if (!r.isEmpty) {
                val p = Path().apply { moveTo(r.exactCenterX(), r.exactCenterY()) }
                dispatchGesture(GestureDescription.Builder().addStroke(GestureDescription.StrokeDescription(p, 0, 80)).build(), null, null)
                return true
            }
        }
        for (i in 0 until node.childCount) {
            if (searchAndTap(node.getChild(i), q)) return true
        }
        return false
    }
}
""")

w("app/src/main/java/com/maya/handsfree/MainActivity.kt", r"""
package com.maya.handsfree

import android.Manifest
import android.content.Intent
import android.content.pm.PackageManager
import android.content.res.ColorStateList
import android.graphics.Color
import android.media.AudioFormat
import android.media.AudioRecord
import android.media.MediaRecorder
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
import android.view.View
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
import kotlin.math.abs

class MainActivity : AppCompatActivity(), TextToSpeech.OnInitListener {
    private lateinit var etApiKey: EditText
    private lateinit var mayaOrb: View
    private lateinit var tvOrbIcon: TextView
    private lateinit var tvStatus: TextView
    private lateinit var btnToggleMaya: Button
    private lateinit var tvTranscript: TextView
    private lateinit var scrollChat: ScrollView
    private var sr: SpeechRecognizer? = null
    private var tts: TextToSpeech? = null
    private var active = false
    private var speaking = false
    private var bargeInJob: Job? = null
    private val handler = Handler(Looper.getMainLooper())
    private val client = OkHttpClient()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
        etApiKey = findViewById(R.id.etApiKey)
        mayaOrb = findViewById(R.id.mayaOrb)
        tvOrbIcon = findViewById(R.id.tvOrbIcon)
        tvStatus = findViewById(R.id.tvStatus)
        btnToggleMaya = findViewById(R.id.btnToggleMaya)
        tvTranscript = findViewById(R.id.tvTranscript)
        scrollChat = findViewById(R.id.scrollChat)
        tts = TextToSpeech(this, this, "com.google.android.tts")

        val prefs = getSharedPreferences("maya", MODE_PRIVATE)
        etApiKey.setText(prefs.getString("key", ""))
        findViewById<Button>(R.id.btnSaveKey).setOnClickListener {
            prefs.edit().putString("key", etApiKey.text.toString().trim()).apply()
            Toast.makeText(this, "API Key सेव हो गई", Toast.LENGTH_SHORT).show()
        }
        findViewById<Button>(R.id.btnAccessibility).setOnClickListener {
            startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS))
        }
        btnToggleMaya.setOnClickListener {
            if (!active) startCheck() else stopMaya()
        }
        mayaOrb.setOnClickListener {
            if (!active) startCheck()
            else if (speaking) interruptAndListen()
            else listen()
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
        btnToggleMaya.text = "माया बंद करें"
        btnToggleMaya.backgroundTintList = ColorStateList.valueOf(Color.parseColor("#DC2626"))
        tvOrbIcon.text = "✨"
        tvTranscript.text = ""
        say("जी, मैं माया हूँ। बताइए, मैं आपकी क्या मदद करूँ?")
    }

    private fun stopMaya() {
        active = false; speaking = false
        bargeInJob?.cancel()
        btnToggleMaya.text = "माया शुरू करें"
        btnToggleMaya.backgroundTintList = ColorStateList.valueOf(Color.parseColor("#0284C7"))
        tvOrbIcon.text = "🎙️"
        mayaOrb.animate().scaleX(1f).scaleY(1f).setDuration(200).start()
        tvStatus.text = "माया रुकी हुई है"
        sr?.destroy(); sr = null; tts?.stop()
    }

    private fun interruptAndListen() {
        bargeInJob?.cancel()
        tts?.stop()
        speaking = false
        mayaOrb.scaleX = 1.15f; mayaOrb.scaleY = 1.15f
        handler.postDelayed({ listen() }, 120)
    }

    private fun startBargeInMonitor() {
        bargeInJob?.cancel()
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) return
        bargeInJob = CoroutineScope(Dispatchers.IO).launch {
            delay(650)
            val rate = 16000
            val minBuf = AudioRecord.getMinBufferSize(rate, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT)
            if (minBuf <= 0) return@launch
            var rec: AudioRecord? = null
            try {
                rec = AudioRecord(MediaRecorder.AudioSource.VOICE_COMMUNICATION, rate, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT, minBuf)
                if (rec.state != AudioRecord.STATE_INITIALIZED) return@launch
                rec.startRecording()
                val buf = ShortArray(minBuf)
                var loudHits = 0
                while (isActive && active && speaking) {
                    val read = rec.read(buf, 0, buf.size)
                    if (read > 0) {
                        var sum = 0L
                        for (i in 0 until read) sum += abs(buf[i].toInt())
                        val avg = sum / read
                        if (avg > 2600) {
                            loudHits++
                            if (loudHits >= 2) {
                                withContext(Dispatchers.Main) {
                                    if (active && speaking) interruptAndListen()
                                }
                                break
                            }
                        } else {
                            loudHits = 0
                        }
                    }
                    delay(80)
                }
            } catch (_: Exception) {
            } finally {
                try { rec?.stop(); rec?.release() } catch (_: Exception) {}
            }
        }
    }

    private fun listen() {
        if (!active || speaking) return
        bargeInJob?.cancel()
        handler.post {
            try {
                sr?.destroy()
                sr = SpeechRecognizer.createSpeechRecognizer(this)
                sr?.setRecognitionListener(object : RecognitionListener {
                    override fun onReadyForSpeech(b: Bundle?) { tvStatus.text = "मैं सुन रही हूँ..." }
                    override fun onBeginningOfSpeech() {}
                    override fun onRmsChanged(db: Float) {
                        val s = 1f + ((db + 2f) / 30f).coerceIn(0f, 0.35f)
                        mayaOrb.scaleX = s; mayaOrb.scaleY = s
                    }
                    override fun onBufferReceived(b: ByteArray?) {}
                    override fun onEndOfSpeech() { mayaOrb.scaleX = 1f; mayaOrb.scaleY = 1f }
                    override fun onError(e: Int) { if (active && !speaking) handler.postDelayed({ listen() }, 350) }
                    override fun onPartialResults(b: Bundle?) {}
                    override fun onEvent(t: Int, b: Bundle?) {}
                    override fun onResults(b: Bundle?) {
                        val txt = b?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)?.firstOrNull()?.trim() ?: ""
                        if (txt.isNotBlank()) { log("आप: $txt"); process(txt) }
                        else if (active && !speaking) handler.postDelayed({ listen() }, 250)
                    }
                })
                val i = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
                    putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                    putExtra(RecognizerIntent.EXTRA_LANGUAGE, "hi-IN")
                }
                sr?.startListening(i)
            } catch (_: Exception) { handler.postDelayed({ listen() }, 800) }
        }
    }

    private fun openPkg(pkg: String, label: String): Boolean {
        val intent = packageManager.getLaunchIntentForPackage(pkg) ?: return false
        startActivity(intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
        reply("जी, $label खोल दिया है।")
        return true
    }

    private fun process(raw: String) {
        val t = raw.lowercase()
        val acc = MayaAccessibilityService.instance

        if (t.contains("वापस") || t.contains("बैक") || t.contains("back")) {
            if (acc == null) return reply("कृपया पहले स्क्रीन कंट्रोल चालू कर दें।")
            acc.goBack(); return reply("जी, वापस आ गई हूँ।")
        }
        if (t.contains("होम") || t.contains("home")) {
            if (acc == null) return reply("कृपया पहले स्क्रीन कंट्रोल चालू कर दें।")
            acc.goHome(); return reply("जी, होम स्क्रीन पर आ गए हैं।")
        }
        if (t.contains("नीचे") || t.contains("scroll down")) {
            if (acc == null) return reply("कृपया पहले स्क्रीन कंट्रोल चालू कर दें।")
            acc.scroll(true); return reply("नीचे स्क्रॉल कर दिया है।")
        }
        if (t.contains("ऊपर") || t.contains("scroll up")) {
            if (acc == null) return reply("कृपया पहले स्क्रीन कंट्रोल चालू कर दें।")
            acc.scroll(false); return reply("ऊपर स्क्रॉल कर दिया है।")
        }
        if (t.contains("क्लिक") || t.contains("टच") || t.contains("दबाओ") || t.contains("click") || t.contains("tap")) {
            if (acc == null) return reply("क्लिक करने के लिए पहले स्क्रीन कंट्रोल चालू कर दें।")
            val target = raw.replace(Regex("(?i)माया|पर|को|क्लिक|टच|दबाओ|करो|करें|click|tap|on|ओं|एप|app"), "").trim()
            if (acc.clickText(target)) return reply("जी, $target पर क्लिक कर दिया है।")
            return reply("माफ़ कीजिए, स्क्रीन पर $target नहीं दिखा।")
        }

        if (t.contains("मैसेज") || t.contains("संदेश") || t.contains("लिखो") || t.contains("भेजो") || t.contains("message") || t.contains("send")) {
            val cleaned = raw.replace(Regex("(?i)माया|व्हाट्सएप|whatsapp|पर|में|मैसेज|संदेश|भेजो|भेजें|send|message"), " ").trim()
            val parts = cleaned.split(Regex("को|कि|की|to|that"), limit = 2)
            val name = parts.getOrNull(0)?.trim() ?: ""
            val msgText = parts.getOrNull(1)?.trim() ?: ""
            if (name.isNotBlank() && msgText.isNotBlank()) {
                val num = findPhone(name)
                if (num != null) {
                    var digits = num.replace(Regex("[^0-9]"), "")
                    if (digits.length == 10) digits = "91$digits"
                    val uri = Uri.parse("https://api.whatsapp.com/send?phone=$digits&text=${URLEncoder.encode(msgText, "UTF-8")}")
                    startActivity(Intent(Intent.ACTION_VIEW, uri).setPackage("com.whatsapp").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                    handler.postDelayed({ MayaAccessibilityService.instance?.clickWhatsAppSend() }, 2500)
                    return reply("जी, $name को व्हाट्सएप पर मैसेज भेज रही हूँ।")
                }
            }
            if (acc != null && raw.isNotBlank()) {
                val onlyMsg = raw.replace(Regex("(?i)माया|मैसेज|लिखो|भेजो|टाइप|करो|type|send"), "").trim()
                if (acc.typeInFocusedBox(onlyMsg)) {
                    handler.postDelayed({ acc.clickWhatsAppSend() }, 800)
                    return reply("मैसेज लिखकर भेज दिया है।")
                }
            }
            return reply("मैसेज भेजने के लिए बोलें: स्वीटी को मैसेज भेजो कि मैं आ रहा हूँ।")
        }

        if (t.contains("सॉन्ग") || t.contains("गाना") || t.contains("गाने") || t.contains("song") || t.contains("बजाओ") || t.contains("सर्च") || t.contains("search")) {
            val q = raw.replace(Regex("(?i)माया|यूट्यूब|युटुब|youtube|पर|में|चलाओ|बजाओ|सुनाओ|सर्च|करो|करें|play|search"), "").trim().ifBlank { "hindi song" }
            val intent = Intent(Intent.ACTION_SEARCH).apply {
                setPackage("com.google.android.youtube")
                putExtra("query", q)
                addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            }
            try { startActivity(intent) } catch (_: Exception) {
                startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://www.youtube.com/results?search_query=${URLEncoder.encode(q, "UTF-8")}")).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
            }
            handler.postDelayed({ MayaAccessibilityService.instance?.tapYouTubeFirstVideo() }, 2800)
            return reply("जी, यूट्यूब पर $q चला रही हूँ।")
        }

        if (t.contains("कॉल") || t.contains("फोन") || t.contains("call")) {
            val name = raw.replace(Regex("(?i)माया|को|कॉल|फोन|लगाओ|लगाएं|करो|करें|call"), "").trim()
            val num = findPhone(name)
            if (num != null) {
                val act = if (ContextCompat.checkSelfPermission(this, Manifest.permission.CALL_PHONE) == PackageManager.PERMISSION_GRANTED) Intent.ACTION_CALL else Intent.ACTION_DIAL
                startActivity(Intent(act, Uri.parse("tel:${num.replace(Regex("[^+0-9]"), "")}")).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                return reply("जी, $name को कॉल लगा रही हूँ।")
            }
            return reply("माफ़ कीजिए, कॉन्टैक्ट्स में $name का नंबर नहीं मिला।")
        }

        if (t.contains("खोल") || t.contains("ओपन") || t.contains("ऑन") || t.contains("चला") || t.contains("open")) {
            if (t.contains("यूट्यूब") || t.contains("युटुब") || t.contains("youtube")) { if (openPkg("com.google.android.youtube", "यूट्यूब")) return }
            if (t.contains("व्हाट्सएप") || t.contains("whatsapp")) { if (openPkg("com.whatsapp", "व्हाट्सएप")) return }
            if (t.contains("कैमरा") || t.contains("camera")) {
                startActivity(Intent(MediaStore.INTENT_ACTION_STILL_IMAGE_CAMERA).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                return reply("जी, कैमरा खोल दिया है।")
            }
            if (t.contains("क्रोम") || t.contains("chrome")) { if (openPkg("com.android.chrome", "क्रोम")) return }
            if (t.contains("मैप्स") || t.contains("maps")) { if (openPkg("com.google.android.apps.maps", "मैप्स")) return }
            if (t.contains("सेटिंग") || t.contains("settings")) {
                startActivity(Intent(Settings.ACTION_SETTINGS).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                return reply("जी, सेटिंग खोल दी है।")
            }
            val q = raw.replace(Regex("(?i)माया|खोलो|खोलें|ओपन|ऑन|चलाओ|करो|करें|open|on|app|ऐप|एप"), "").trim()
            for (app in packageManager.getInstalledApplications(0)) {
                val lbl = packageManager.getApplicationLabel(app).toString()
                if (lbl.contains(q, true) || app.packageName.contains(q, true)) {
                    packageManager.getLaunchIntentForPackage(app.packageName)?.let {
                        startActivity(it.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                        return reply("जी, $lbl खोल दिया है।")
                    }
                }
            }
            return reply("माफ़ कीजिए, $q ऐप फ़ोन में नहीं मिला।")
        }

        val key = etApiKey.text.toString().trim()
        if (key.isBlank()) return reply("कृपया ऊपर अपनी Gemini API Key डालकर Save कर दें।")
        tvStatus.text = "सोच रही हूँ..."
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
        val body = JSONObject().put("contents", JSONArray().put(JSONObject().put("parts", JSONArray().put(JSONObject().put("text", "तुम माया हो—एक बेहद विनम्र, मधुर और आत्मीय हिंदी महिला सहायक। बिल्कुल स्वाभाविक बोलचाल की हिंदी में केवल 1 से 2 छोटे वाक्यों में जवाब दो। यह मत कहो कि मैंने कोई ऐप खोला या गाना चलाया: $q")))))
        val req = Request.Builder().url(url).post(body.toString().toRequestBody("application/json".toMediaType())).build()
        client.newCall(req).execute().use { r ->
            if (!r.isSuccessful) "सर्वर त्रुटि (${r.code})"
            else JSONObject(r.body!!.string()).getJSONArray("candidates").getJSONObject(0).getJSONObject("content").getJSONArray("parts").getJSONObject(0).getString("text").replace("*", "").trim()
        }
    } catch (e: Exception) { "इंटरनेट त्रुटि: ${e.localizedMessage}" }

    private fun reply(msg: String) { log("माया: $msg"); say(msg) }
    private fun say(msg: String) {
        if (!active) return
        speaking = true
        sr?.destroy(); sr = null
        tvStatus.text = "माया बोल रही है... (बीच में बोलें)"
        tts?.speak(msg, TextToSpeech.QUEUE_FLUSH, null, "M")
        startBargeInMonitor()
    }
    private fun log(s: String) {
        tvTranscript.text = "${tvTranscript.text}\n\n$s".trim()
        scrollChat.post { scrollChat.fullScroll(View.FOCUS_DOWN) }
    }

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
            tts?.setPitch(1.06f)
            tts?.setSpeechRate(0.95f)
            tts?.setOnUtteranceProgressListener(object : UtteranceProgressListener() {
                override fun onStart(u: String?) {}
                override fun onDone(u: String?) {
                    bargeInJob?.cancel()
                    speaking = false
                    if (active) handler.postDelayed({ listen() }, 250)
                }
                override fun onError(u: String?) {
                    bargeInJob?.cancel()
                    speaking = false
                    if (active) handler.postDelayed({ listen() }, 250)
                }
            })
        }
    }
    override fun onDestroy() { super.onDestroy(); stopMaya(); tts?.shutdown() }
}
""")
print("PART 2 OK")
