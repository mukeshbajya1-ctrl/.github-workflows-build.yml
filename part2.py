import os, textwrap

def w(p, c):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(textwrap.dedent(c).lstrip("\n"))

w("app/src/main/java/com/maya/handsfree/MayaAccessibilityService.kt", r"""
package com.maya.handsfree
import android.accessibilityservice.AccessibilityService
import android.accessibilityservice.GestureDescription
import android.graphics.Path
import android.view.accessibility.AccessibilityEvent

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
}
""")

w("app/src/main/java/com/maya/handsfree/MainActivity.kt", r"""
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
import android.provider.Settings
import android.speech.RecognitionListener
import android.speech.RecognizerIntent
import android.speech.SpeechRecognizer
import android.speech.tts.TextToSpeech
import android.speech.tts.UtteranceProgressListener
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
        tts = TextToSpeech(this, this)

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

    private fun process(raw: String) {
        val t = raw.lowercase()
        if (t.contains("वापस") || t.contains("back")) { MayaAccessibilityService.instance?.goBack(); return reply("ठीक है, वापस जा रही हूँ।") }
        if (t.contains("होम") || t.contains("home")) { MayaAccessibilityService.instance?.goHome(); return reply("होम स्क्रीन पर आ गए हैं।") }
        if (t.contains("नीचे स्क्रॉल") || t.contains("scroll down")) { MayaAccessibilityService.instance?.scroll(true); return reply("नीचे स्क्रॉल कर दिया है।") }
        if (t.contains("ऊपर स्क्रॉल") || t.contains("scroll up")) { MayaAccessibilityService.instance?.scroll(false); return reply("ऊपर स्क्रॉल कर दिया है।") }

        if (t.contains("कॉल") || t.contains("call")) {
            val name = raw.replace(Regex("(?i)माया|को|कॉल|लगाओ|करो|call"), "").trim()
            val num = findPhone(name)
            if (num != null) {
                val act = if (ContextCompat.checkSelfPermission(this, Manifest.permission.CALL_PHONE) == PackageManager.PERMISSION_GRANTED) Intent.ACTION_CALL else Intent.ACTION_DIAL
                startActivity(Intent(act, Uri.parse("tel:${num.replace(Regex("[^+0-9]"), "")}")).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                return reply("$name को कॉल लगा रही हूँ।")
            }
            return reply("$name का नंबर नहीं मिला।")
        }

        if (t.contains("खोलो") || t.contains("open")) {
            val q = raw.replace(Regex("(?i)माया|खोलो|ओपन|open|app"), "").trim()
            val map = mapOf("यूट्यूब" to "youtube", "व्हाट्सएप" to "whatsapp", "कैमरा" to "camera", "मैप्स" to "maps", "क्रोम" to "chrome", "सेटिंग" to "settings")
            val target = map[q.lowercase()] ?: q.lowercase()
            for (app in packageManager.getInstalledApplications(0)) {
                val lbl = packageManager.getApplicationLabel(app).toString()
                if (lbl.contains(target, true) || app.packageName.contains(target, true)) {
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
        contentResolver.query(ContactsContract.CommonDataKinds.Phone.CONTENT_URI, arrayOf(ContactsContract.CommonDataKinds.Phone.DISPLAY_NAME, ContactsContract.CommonDataKinds.Phone.NUMBER), null, null, null)?.use { c ->
            while (c.moveToNext()) if (c.getString(0)?.contains(name, true) == true) return c.getString(1)
        }
        return null
    }

    private fun askGemini(key: String, q: String): String = try {
        val url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key=$key"
        val body = JSONObject().put("contents", JSONArray().put(JSONObject().put("parts", JSONArray().put(JSONObject().put("text", "तुम माया हो, हिंदी वॉयस असिस्टेंट। 2 वाक्यों में छोटा जवाब दो: $q")))))
        val req = Request.Builder().url(url).post(body.toString().toRequestBody("application/json".toMediaType())).build()
        client.newCall(req).execute().use { r ->
            if (!r.isSuccessful) "सर्वर त्रुटि (${r.code})"
            else JSONObject(r.body!!.string()).getJSONArray("candidates").getJSONObject(0).getJSONObject("content").getJSONArray("parts").getJSONObject(0).getString("text").replace("*", "").trim()
        }
    } catch (e: Exception) { "इंटरनेट त्रुटि: ${e.localizedMessage}" }

    private fun reply(msg: String) { log("माया: $msg"); say(msg) }
    private fun say(msg: String) { if (!active) return; speaking = true; tvStatus.text = "स्थिति: बोल रही हूँ..."; tts?.speak(msg, TextToSpeech.QUEUE_FLUSH, null, "M") }
    private fun log(s: String) { tvTranscript.text = "${tvTranscript.text}\n\n$s".trim() }

    override fun onInit(s: Int) {
        if (s == TextToSpeech.SUCCESS) {
            tts?.language = Locale("hi", "IN")
            tts?.setOnUtteranceProgressListener(object : UtteranceProgressListener() {
                override fun onStart(u: String?) {}
                override fun onDone(u: String?) { speaking = false; if (active) handler.postDelayed({ listen() }, 300) }
                override fun onError(u: String?) { speaking = false; if (active) handler.postDelayed({ listen() }, 300) }
            })
        }
    }
    override fun onDestroy() { super.onDestroy(); stopMaya(); tts?.shutdown() }
}
""")
print("PART 2 OK")
