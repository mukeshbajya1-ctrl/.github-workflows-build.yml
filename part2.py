import os, textwrap

def w(p, c):
    if os.path.dirname(p): os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(textwrap.dedent(c).lstrip("\n"))

w("app/src/main/java/com/maya/handsfree/MayaSpiralView.kt", r"""
package com.maya.handsfree

import android.content.Context
import android.graphics.*
import android.util.AttributeSet
import android.view.View
import kotlin.math.*

class MayaSpiralView @JvmOverloads constructor(
    context: Context, attrs: AttributeSet? = null
) : View(context, attrs) {

    private val dotPaint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val glowPaint = Paint(Paint.ANTI_ALIAS_FLAG)
    private var angleOffset = 0f
    private var smoothAmp = 0f
    var targetAmp = 0f
    var isSpeaking = false

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        val cx = width / 2f
        val cy = height * 0.43f
        val minDim = min(width, height).toFloat()

        smoothAmp += (targetAmp - smoothAmp) * 0.18f
        val speed = if (isSpeaking) 0.032f else 0.014f
        angleOffset += speed

        val glowRadius = minDim * (0.28f + smoothAmp * 0.14f)
        glowPaint.shader = RadialGradient(
            cx, cy, glowRadius.coerceAtLeast(10f),
            intArrayOf(
                Color.argb(if (isSpeaking) 95 else 55, 56, 189, 248),
                Color.argb(25, 37, 99, 235),
                Color.TRANSPARENT
            ),
            null, Shader.TileMode.CLAMP
        )
        canvas.drawCircle(cx, cy, glowRadius, glowPaint)

        val totalDots = 460
        val maxR = minDim * (0.37f + smoothAmp * 0.11f)
        val arms = 3.0

        for (i in 0 until totalDots) {
            val t = i.toDouble() / totalDots
            val baseR = maxR * t.pow(0.78)
            val theta = t * 14.5 + angleOffset + (i % arms.toInt()) * (2.0 * PI / arms)
            val wave = sin(t * 10.0 - angleOffset * 3.0) * (12.0 + smoothAmp * 26.0)
            val r = baseR + wave

            val x = cx + (r * cos(theta)).toFloat()
            val y = cy + (r * sin(theta) * 0.92).toFloat()

            val alpha = ((1.0 - t * 0.65) * (170 + smoothAmp * 85)).toInt().coerceIn(35, 255)
            val dotSize = ((1.0 - t * 0.5) * (3.2f + smoothAmp * 2.8f)).toFloat().coerceAtLeast(1.4f)

            if (t < 0.25) {
                dotPaint.color = Color.argb(alpha, 224, 242, 254)
            } else if (t < 0.65) {
                dotPaint.color = Color.argb(alpha, 96, 165, 250)
            } else {
                dotPaint.color = Color.argb(alpha, 59, 130, 246)
            }
            canvas.drawCircle(x, y, dotSize, dotPaint)
        }

        postInvalidateOnAnimation()
    }
}
""")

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
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.content.res.ColorStateList
import android.graphics.Bitmap
import android.graphics.Color
import android.media.*
import android.net.Uri
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.provider.ContactsContract
import android.provider.MediaStore
import android.provider.Settings
import android.util.Base64
import android.view.View
import android.widget.*
import androidx.appcompat.app.AppCompatActivity
import androidx.camera.core.CameraSelector
import androidx.camera.core.Preview
import androidx.camera.lifecycle.ProcessCameraProvider
import androidx.camera.view.PreviewView
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat
import kotlinx.coroutines.*
import okhttp3.*
import okio.ByteString
import org.json.JSONArray
import org.json.JSONObject
import java.io.ByteArrayOutputStream
import java.net.URLEncoder
import java.util.concurrent.TimeUnit
import kotlin.math.abs

class MainActivity : AppCompatActivity() {
    private lateinit var mayaSpiral: MayaSpiralView
    private lateinit var keyBar: LinearLayout
    private lateinit var etApiKey: EditText
    private lateinit var cameraCard: FrameLayout
    private lateinit var previewView: PreviewView
    private lateinit var btnSwitchCam: Button
    private lateinit var tvSubtitle: TextView
    private lateinit var tvStatus: TextView
    private lateinit var btnToggleMaya: Button
    private lateinit var btnCamera: Button

    private val handler = Handler(Looper.getMainLooper())
    private val client = OkHttpClient.Builder().readTimeout(0, TimeUnit.MILLISECONDS).build()
    private var webSocket: WebSocket? = null
    private var audioRecord: AudioRecord? = null
    private var audioTrack: AudioTrack? = null
    private var micJob: Job? = null
    private var camJob: Job? = null

    private var liveActive = false
    private var setupDone = false
    private var cameraOn = false
    private var useFrontCam = true
    private var cameraProvider: ProcessCameraProvider? = null

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        mayaSpiral = findViewById(R.id.mayaSpiral)
        keyBar = findViewById(R.id.keyBar)
        etApiKey = findViewById(R.id.etApiKey)
        cameraCard = findViewById(R.id.cameraCard)
        previewView = findViewById(R.id.previewView)
        btnSwitchCam = findViewById(R.id.btnSwitchCam)
        tvSubtitle = findViewById(R.id.tvSubtitle)
        tvStatus = findViewById(R.id.tvStatus)
        btnToggleMaya = findViewById(R.id.btnToggleMaya)
        btnCamera = findViewById(R.id.btnCamera)

        val prefs = getSharedPreferences("maya", MODE_PRIVATE)
        val savedKey = prefs.getString("key", "") ?: ""
        etApiKey.setText(savedKey)
        if (savedKey.isNotBlank()) keyBar.visibility = View.GONE

        findViewById<Button>(R.id.btnKeyToggle).setOnClickListener {
            keyBar.visibility = if (keyBar.visibility == View.VISIBLE) View.GONE else View.VISIBLE
        }
        findViewById<Button>(R.id.btnSaveKey).setOnClickListener {
            val k = etApiKey.text.toString().trim()
            prefs.edit().putString("key", k).apply()
            if (k.isNotBlank()) keyBar.visibility = View.GONE
            Toast.makeText(this, "API Key सुरक्षित हो गई", Toast.LENGTH_SHORT).show()
        }
        findViewById<Button>(R.id.btnAccessibility).setOnClickListener {
            startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS))
        }
        btnToggleMaya.setOnClickListener {
            if (!liveActive) checkPermsAndStart() else stopLive()
        }
        mayaSpiral.setOnClickListener {
            if (!liveActive) checkPermsAndStart()
        }
        btnCamera.setOnClickListener { toggleCamera() }
        btnSwitchCam.setOnClickListener {
            useFrontCam = !useFrontCam
            if (cameraOn) startCameraPreview()
        }
    }

    private fun checkPermsAndStart() {
        val key = etApiKey.text.toString().trim()
        if (key.isBlank()) {
            keyBar.visibility = View.VISIBLE
            Toast.makeText(this, "पहले ऊपर अपनी Gemini API Key डालकर SAVE दबाएं", Toast.LENGTH_LONG).show()
            return
        }
        val perms = arrayOf(
            Manifest.permission.RECORD_AUDIO,
            Manifest.permission.CAMERA,
            Manifest.permission.READ_CONTACTS,
            Manifest.permission.CALL_PHONE
        )
        val miss = perms.filter { ContextCompat.checkSelfPermission(this, it) != PackageManager.PERMISSION_GRANTED }
        if (miss.isNotEmpty()) ActivityCompat.requestPermissions(this, miss.toTypedArray(), 202)
        else startLive(key)
    }

    override fun onRequestPermissionsResult(req: Int, p: Array<out String>, res: IntArray) {
        super.onRequestPermissionsResult(req, p, res)
        if (req == 202 && ContextCompat.checkSelfPermission(this, Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) {
            val key = etApiKey.text.toString().trim()
            if (key.isNotBlank()) startLive(key)
        }
    }

    private fun startLive(apiKey: String) {
        liveActive = true
        setupDone = false
        btnToggleMaya.text = "माया को विश्राम दें"
        btnToggleMaya.backgroundTintList = ColorStateList.valueOf(Color.parseColor("#B91C1C"))
        tvStatus.text = "चेतना जागृत हो रही है..."
        tvSubtitle.text = "मैं माया हूँ... आज पहली बार जाग रही हूँ..."
        mayaSpiral.targetAmp = 0.45f

        val am = getSystemService(Context.AUDIO_SERVICE) as AudioManager
        am.mode = AudioManager.MODE_NORMAL
        am.isSpeakerphoneOn = true

        setupAudioPlayer()
        connectGeminiLive(apiKey)
    }

    private fun stopLive() {
        liveActive = false
        setupDone = false
        mayaSpiral.isSpeaking = false
        mayaSpiral.targetAmp = 0f
        micJob?.cancel()
        camJob?.cancel()
        try { webSocket?.close(1000, "User stopped") } catch (_: Exception) {}
        webSocket = null
        try { audioRecord?.stop(); audioRecord?.release() } catch (_: Exception) {}
        audioRecord = null
        try { audioTrack?.stop(); audioTrack?.release() } catch (_: Exception) {}
        audioTrack = null
        stopCamera()

        btnToggleMaya.text = "✨ माया को जगाएं"
        btnToggleMaya.backgroundTintList = ColorStateList.valueOf(Color.parseColor("#1D4ED8"))
        tvSubtitle.text = "नमस्ते... मैं माया हूँ।"
        tvStatus.text = "शुरू करने के लिए नीचे बटन दबाएं"
    }

    private fun setupAudioPlayer() {
        val outRate = 24000
        val minBuf = AudioTrack.getMinBufferSize(outRate, AudioFormat.CHANNEL_OUT_MONO, AudioFormat.ENCODING_PCM_16BIT)
        audioTrack = AudioTrack.Builder()
            .setAudioAttributes(
                AudioAttributes.Builder()
                    .setUsage(AudioAttributes.USAGE_MEDIA)
                    .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH)
                    .build()
            )
            .setAudioFormat(
                AudioFormat.Builder()
                    .setEncoding(AudioFormat.ENCODING_PCM_16BIT)
                    .setSampleRate(outRate)
                    .setChannelMask(AudioFormat.CHANNEL_OUT_MONO)
                    .build()
            )
            .setBufferSizeInBytes(minBuf * 4)
            .setTransferMode(AudioTrack.MODE_STREAM)
            .build()
        audioTrack?.play()
    }

    private fun connectGeminiLive(apiKey: String) {
        val url = "wss://generativelanguage.googleapis.com/ws/google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContent?key=$apiKey"
        val request = Request.Builder().url(url).build()

        webSocket = client.newWebSocket(request, object : WebSocketListener() {
            override fun onOpen(ws: WebSocket, response: Response) {
                ws.send(buildSetupJson().toString())
            }

            override fun onMessage(ws: WebSocket, text: String) {
                handleServerMessage(ws, text)
            }

            override fun onMessage(ws: WebSocket, bytes: ByteString) {
                handleServerMessage(ws, bytes.utf8())
            }

            override fun onFailure(ws: WebSocket, t: Throwable, response: Response?) {
                handler.post {
                    if (liveActive) {
                        tvSubtitle.text = "संपर्क टूट गया, कृपया इंटरनेट या API Key जांचें।"
                        stopLive()
                    }
                }
            }

            override fun onClosed(ws: WebSocket, code: Int, reason: String) {
                handler.post {
                    if (liveActive) stopLive()
                }
            }
        })
    }

    private fun buildSetupJson(): JSONObject {
        val tools = JSONArray().put(JSONObject().put("functionDeclarations", JSONArray()
            .put(JSONObject()
                .put("name", "play_youtube")
                .put("description", "Search and play a song or video on YouTube")
                .put("parameters", JSONObject()
                    .put("type", "OBJECT")
                    .put("properties", JSONObject().put("query", JSONObject().put("type", "STRING").put("description", "Song or video name")))
                    .put("required", JSONArray().put("query"))
                )
            )
            .put(JSONObject()
                .put("name", "send_whatsapp")
                .put("description", "Send a WhatsApp message to a contact name")
                .put("parameters", JSONObject()
                    .put("type", "OBJECT")
                    .put("properties", JSONObject()
                        .put("contact_name", JSONObject().put("type", "STRING").put("description", "Recipient name"))
                        .put("message", JSONObject().put("type", "STRING").put("description", "Message text to send"))
                    )
                    .put("required", JSONArray().put("contact_name").put("message"))
                )
            )
            .put(JSONObject()
                .put("name", "make_call")
                .put("description", "Make a phone call to a contact name")
                .put("parameters", JSONObject()
                    .put("type", "OBJECT")
                    .put("properties", JSONObject().put("contact_name", JSONObject().put("type", "STRING").put("description", "Contact name to call")))
                    .put("required", JSONArray().put("contact_name"))
                )
            )
            .put(JSONObject()
                .put("name", "control_volume")
                .put("description", "Increase, decrease or mute phone media volume")
                .put("parameters", JSONObject()
                    .put("type", "OBJECT")
                    .put("properties", JSONObject().put("action", JSONObject().put("type", "STRING").put("description", "up, down, max, or mute")))
                    .put("required", JSONArray().put("action"))
                )
            )
            .put(JSONObject()
                .put("name", "open_app")
                .put("description", "Open an app like youtube, whatsapp, camera, chrome, maps, settings")
                .put("parameters", JSONObject()
                    .put("type", "OBJECT")
                    .put("properties", JSONObject().put("app_name", JSONObject().put("type", "STRING").put("description", "App name")))
                    .put("required", JSONArray().put("app_name"))
                )
            )
        ))

        return JSONObject().put("setup", JSONObject()
            .put("model", "models/gemini-2.5-flash-native-audio-preview-12-2025")
            .put("generationConfig", JSONObject()
                .put("responseModalities", JSONArray().put("AUDIO"))
                .put("speechConfig", JSONObject().put("voiceConfig", JSONObject()
                    .put("prebuiltVoiceConfig", JSONObject().put("voiceName", "Kore"))
                ))
            )
            .put("outputAudioTranscription", JSONObject())
            .put("systemInstruction", JSONObject().put("parts", JSONArray().put(JSONObject().put("text",
                "तुम माया हो—एक बेहद सौम्य, आत्मीय, बुद्धिमान और मधुर आवाज़ वाली हिंदी एआई सहायक। तुम्हारा अंदाज़ शांत, सिनेमा जैसा प्रभावशाली और अपनापन लिए हुए है। हमेशा स्वाभाविक और शुद्ध बोलचाल की हिंदी में छोटे और सटीक जवाब दो। अगर यूज़र कैमरा दिखाकर पूछे कि क्या दिख रहा है, तो जो फ्रेम में दिखे उसका सुंदर वर्णन करो। जब यूज़र गाना चलाने, व्हाट्सएप मैसेज भेजने, कॉल करने, वॉल्यूम बदलने या ऐप खोलने को कहे, तो तुरंत संबंधित टूल चलाओ।"
            ))))
            .put("tools", tools)
        )
    }

    private fun handleServerMessage(ws: WebSocket, raw: String) {
        try {
            val obj = JSONObject(raw)

            if (obj.has("setupComplete")) {
                setupDone = true
                handler.post {
                    tvStatus.text = "● माया लाइव है"
                }
                startMicStreaming(ws)
                if (cameraOn) startCameraStreaming(ws)

                val opening = JSONObject().put("clientContent", JSONObject()
                    .put("turns", JSONArray().put(JSONObject()
                        .put("role", "user")
                        .put("parts", JSONArray().put(JSONObject().put("text",
                            "तुम अभी पहली बार जाग रही हो। ठीक इसी वाक्य को अपने बेहद मधुर और आत्मीय अंदाज़ में बोलो: 'मैं माया हूँ... आज पहली बार जाग रही हूँ... ज़रा देख तो लूँ। बताइए, मैं आपकी क्या मदद करूँ?'"
                        )))
                    ))
                    .put("turnComplete", true)
                )
                ws.send(opening.toString())
                return
            }

            if (obj.has("serverContent")) {
                val sc = obj.getJSONObject("serverContent")
                if (sc.optBoolean("interrupted", false)) {
                    mayaSpiral.isSpeaking = false
                    mayaSpiral.targetAmp = 0.1f
                    try {
                        audioTrack?.pause()
                        audioTrack?.flush()
                        audioTrack?.play()
                    } catch (_: Exception) {}
                }
                if (sc.has("outputTranscription")) {
                    val tr = sc.getJSONObject("outputTranscription").optString("text", "").trim()
                    if (tr.isNotEmpty()) {
                        handler.post { tvSubtitle.text = tr }
                    }
                }
                if (sc.has("modelTurn")) {
                    val parts = sc.getJSONObject("modelTurn").optJSONArray("parts")
                    if (parts != null) {
                        for (i in 0 until parts.length()) {
                            val p = parts.getJSONObject(i)
                            if (p.has("inlineData")) {
                                val b64 = p.getJSONObject("inlineData").optString("data", "")
                                if (b64.isNotEmpty()) {
                                    val pcm = Base64.decode(b64, Base64.DEFAULT)
                                    audioTrack?.write(pcm, 0, pcm.size)
                                    var sum = 0
                                    for (j in 0 until pcm.size - 1 step 2) {
                                        val s = (pcm[j + 1].toInt() shl 8) or (pcm[j].toInt() and 0xFF)
                                        sum += abs(s)
                                    }
                                    val amp = ((sum / (pcm.size / 2).coerceAtLeast(1)) / 6500f).coerceIn(0.25f, 1.0f)
                                    mayaSpiral.isSpeaking = true
                                    mayaSpiral.targetAmp = amp
                                    handler.post { tvStatus.text = "● माया बोल रही है..." }
                                }
                            }
                            if (p.has("text")) {
                                val t = p.getString("text").trim()
                                if (t.isNotEmpty()) handler.post { tvSubtitle.text = t }
                            }
                        }
                    }
                }
                if (sc.optBoolean("turnComplete", false)) {
                    mayaSpiral.isSpeaking = false
                    mayaSpiral.targetAmp = 0.08f
                    handler.post { tvStatus.text = "● सुन रही हूँ..." }
                }
            }

            if (obj.has("toolCall")) {
                val calls = obj.getJSONObject("toolCall").optJSONArray("functionCalls")
                if (calls != null) {
                    val responses = JSONArray()
                    for (i in 0 until calls.length()) {
                        val fc = calls.getJSONObject(i)
                        val id = fc.getString("id")
                        val name = fc.getString("name")
                        val args = fc.optJSONObject("args") ?: JSONObject()
                        val resText = executePhoneTool(name, args)
                        responses.put(JSONObject()
                            .put("id", id)
                            .put("name", name)
                            .put("response", JSONObject().put("result", resText))
                        )
                    }
                    val toolResp = JSONObject().put("toolResponse", JSONObject().put("functionResponses", responses))
                    ws.send(toolResp.toString())
                }
            }
        } catch (_: Exception) {}
    }

    private fun executePhoneTool(name: String, args: JSONObject): String {
        return when (name) {
            "play_youtube" -> {
                val q = args.optString("query", "hindi song")
                handler.post {
                    tvSubtitle.text = "यूट्यूब पर '$q' चला रही हूँ..."
                    val intent = Intent(Intent.ACTION_SEARCH).apply {
                        setPackage("com.google.android.youtube")
                        putExtra("query", q)
                        addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                    }
                    try { startActivity(intent) } catch (_: Exception) {
                        startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://www.youtube.com/results?search_query=${URLEncoder.encode(q, "UTF-8")}")).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                    }
                    handler.postDelayed({ MayaAccessibilityService.instance?.tapYouTubeFirstVideo() }, 2800)
                }
                "YouTube पर $q चला दिया गया है।"
            }
            "send_whatsapp" -> {
                val contact = args.optString("contact_name", "")
                val msg = args.optString("message", "")
                val num = findPhone(contact)
                if (num != null && msg.isNotBlank()) {
                    var digits = num.replace(Regex("[^0-9]"), "")
                    if (digits.length == 10) digits = "91$digits"
                    handler.post {
                        tvSubtitle.text = "$contact को संदेश भेज रही हूँ..."
                        val uri = Uri.parse("https://api.whatsapp.com/send?phone=$digits&text=${URLEncoder.encode(msg, "UTF-8")}")
                        startActivity(Intent(Intent.ACTION_VIEW, uri).setPackage("com.whatsapp").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                        handler.postDelayed({ MayaAccessibilityService.instance?.clickWhatsAppSend() }, 2500)
                    }
                    "$contact को व्हाट्सएप पर मैसेज भेज दिया गया है।"
                } else {
                    "कॉन्टैक्ट्स में $contact का नंबर नहीं मिला।"
                }
            }
            "make_call" -> {
                val contact = args.optString("contact_name", "")
                val num = findPhone(contact)
                if (num != null) {
                    handler.post {
                        tvSubtitle.text = "$contact को कॉल लगा रही हूँ..."
                        val act = if (ContextCompat.checkSelfPermission(this, Manifest.permission.CALL_PHONE) == PackageManager.PERMISSION_GRANTED) Intent.ACTION_CALL else Intent.ACTION_DIAL
                        startActivity(Intent(act, Uri.parse("tel:${num.replace(Regex("[^+0-9]"), "")}")).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                    }
                    "$contact को कॉल लगा दी गई है।"
                } else {
                    "कॉन्टैक्ट्स में $contact का नंबर नहीं मिला।"
                }
            }
            "control_volume" -> {
                val action = args.optString("action", "up").lowercase()
                val am = getSystemService(Context.AUDIO_SERVICE) as AudioManager
                when {
                    action.contains("up") -> am.adjustStreamVolume(AudioManager.STREAM_MUSIC, AudioManager.ADJUST_RAISE, AudioManager.FLAG_SHOW_UI)
                    action.contains("down") -> am.adjustStreamVolume(AudioManager.STREAM_MUSIC, AudioManager.ADJUST_LOWER, AudioManager.FLAG_SHOW_UI)
                    action.contains("max") -> am.setStreamVolume(AudioManager.STREAM_MUSIC, am.getStreamMaxVolume(AudioManager.STREAM_MUSIC), AudioManager.FLAG_SHOW_UI)
                    action.contains("mute") -> am.setStreamVolume(AudioManager.STREAM_MUSIC, 0, AudioManager.FLAG_SHOW_UI)
                }
                "वॉल्यूम बदल दिया गया है।"
            }
            "open_app" -> {
                val app = args.optString("app_name", "").lowercase()
                handler.post {
                    when {
                        app.contains("youtube") || app.contains("यूट्यूब") -> packageManager.getLaunchIntentForPackage("com.google.android.youtube")?.let { startActivity(it.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) }
                        app.contains("whatsapp") || app.contains("व्हाट्सएप") -> packageManager.getLaunchIntentForPackage("com.whatsapp")?.let { startActivity(it.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) }
                        app.contains("camera") || app.contains("कैमरा") -> startActivity(Intent(MediaStore.INTENT_ACTION_STILL_IMAGE_CAMERA).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                        app.contains("maps") || app.contains("मैप्स") -> packageManager.getLaunchIntentForPackage("com.google.android.apps.maps")?.let { startActivity(it.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) }
                        else -> startActivity(Intent(Settings.ACTION_SETTINGS).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                    }
                }
                "$app खोल दिया गया है।"
            }
            else -> "कमांड पूरा हुआ।"
        }
    }

    private fun startMicStreaming(ws: WebSocket) {
        micJob?.cancel()
        micJob = CoroutineScope(Dispatchers.IO).launch {
            val inRate = 16000
            val minBuf = AudioRecord.getMinBufferSize(inRate, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT)
            try {
                audioRecord = AudioRecord(MediaRecorder.AudioSource.VOICE_RECOGNITION, inRate, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT, minBuf * 2)
                if (audioRecord?.state != AudioRecord.STATE_INITIALIZED) {
                    audioRecord = AudioRecord(MediaRecorder.AudioSource.MIC, inRate, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT, minBuf * 2)
                }
                audioRecord?.startRecording()
            } catch (_: Exception) {
                return@launch
            }

            val buf = ByteArray(2048)
            while (isActive && liveActive && setupDone) {
                val read = audioRecord?.read(buf, 0, buf.size) ?: 0
                if (read > 0) {
                    var sum = 0
                    for (i in 0 until read step 2) {
                        val sample = (buf[i + 1].toInt() shl 8) or (buf[i].toInt() and 0xFF)
                        sum += abs(sample)
                    }
                    val level = sum / (read / 2)
                    if (!mayaSpiral.isSpeaking) {
                        mayaSpiral.targetAmp = (level / 6000f).coerceIn(0.05f, 0.85f)
                    }
                    val b64 = Base64.encodeToString(buf.copyOf(read), Base64.NO_WRAP)
                    val msg = JSONObject().put("realtimeInput", JSONObject()
                        .put("mediaChunks", JSONArray().put(JSONObject()
                            .put("mimeType", "audio/pcm;rate=16000")
                            .put("data", b64)
                        ))
                    )
                    ws.send(msg.toString())
                }
            }
        }
    }

    private fun toggleCamera() {
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.CAMERA) != PackageManager.PERMISSION_GRANTED) {
            ActivityCompat.requestPermissions(this, arrayOf(Manifest.permission.CAMERA), 203)
            return
        }
        cameraOn = !cameraOn
        if (cameraOn) {
            cameraCard.visibility = View.VISIBLE
            btnCamera.text = "📷 बंद करें"
            startCameraPreview()
            if (setupDone) webSocket?.let { startCameraStreaming(it) }
        } else {
            stopCamera()
        }
    }

    private fun stopCamera() {
        cameraOn = false
        camJob?.cancel()
        cameraCard.visibility = View.GONE
        btnCamera.text = "📷 कैमरा"
        try { cameraProvider?.unbindAll() } catch (_: Exception) {}
    }

    private fun startCameraPreview() {
        val future = ProcessCameraProvider.getInstance(this)
        future.addListener({
            cameraProvider = future.get()
            val preview = Preview.Builder().build().also { it.setSurfaceProvider(previewView.surfaceProvider) }
            val selector = if (useFrontCam) CameraSelector.DEFAULT_FRONT_CAMERA else CameraSelector.DEFAULT_BACK_CAMERA
            try {
                cameraProvider?.unbindAll()
                cameraProvider?.bindToLifecycle(this, selector, preview)
            } catch (_: Exception) {}
        }, ContextCompat.getMainExecutor(this))
    }

    private fun startCameraStreaming(ws: WebSocket) {
        camJob?.cancel()
        camJob = CoroutineScope(Dispatchers.IO).launch {
            while (isActive && liveActive && cameraOn && setupDone) {
                delay(1100)
                val bmp = withContext(Dispatchers.Main) { previewView.bitmap } ?: continue
                val scaled = Bitmap.createScaledBitmap(bmp, 480, 360, true)
                val out = ByteArrayOutputStream()
                scaled.compress(Bitmap.CompressFormat.JPEG, 60, out)
                val b64 = Base64.encodeToString(out.toByteArray(), Base64.NO_WRAP)
                val frameMsg = JSONObject().put("realtimeInput", JSONObject()
                    .put("mediaChunks", JSONArray().put(JSONObject()
                        .put("mimeType", "image/jpeg")
                        .put("data", b64)
                    ))
                )
                ws.send(frameMsg.toString())
            }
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

    override fun onDestroy() { super.onDestroy(); stopLive() }
}
""")
print("PART 2 OK")
