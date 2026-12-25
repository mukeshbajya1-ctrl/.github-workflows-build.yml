import os, textwrap

def w(p, c):
    if os.path.dirname(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(textwrap.dedent(c).lstrip("\n"))

w("app/src/main/java/com/maya/handsfree/MayaSpiralView.kt", r"""
package com.maya.handsfree

import android.content.Context
import android.graphics.*
import android.util.AttributeSet
import android.view.View
import kotlin.math.*
import kotlin.random.Random

class MayaSpiralView @JvmOverloads constructor(
    context: Context, attrs: AttributeSet? = null
) : View(context, attrs) {

    private val bgPaint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val mistPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
    private val glowStroke = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeCap = Paint.Cap.ROUND
        strokeJoin = Paint.Join.ROUND
    }
    private val strokePaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeCap = Paint.Cap.ROUND
    }
    private val sparkPaint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val borderPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeWidth = 3f
    }

    private var phase = 0f
    private var smoothAmp = 0f
    var targetAmp = 0f
    var isSpeaking = false
    var isLive = false
    var classicAvatarMode = true

    private val p = Path()
    private data class Spark(var x: Float, var y: Float, val r: Float, val speed: Float, val alpha: Int)
    private val sparks = ArrayList<Spark>()

    init {
        setLayerType(LAYER_TYPE_SOFTWARE, null)
        val rnd = Random(108)
        for (i in 0 until 60) {
            sparks.add(
                Spark(
                    x = rnd.nextFloat(),
                    y = rnd.nextFloat(),
                    r = 1.2f + rnd.nextFloat() * 3.0f,
                    speed = 0.0004f + rnd.nextFloat() * 0.0014f,
                    alpha = 70 + rnd.nextInt(150)
                )
            )
        }
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        val w = width.toFloat()
        val h = height.toFloat()
        if (w <= 0f || h <= 0f) return

        val liveAmp = if (MayaForegroundService.isRunning) MayaForegroundService.currentAmp else targetAmp
        val speaking = if (MayaForegroundService.isRunning) MayaForegroundService.isSpeaking else isSpeaking

        smoothAmp += (liveAmp - smoothAmp) * 0.22f
        phase += if (speaking) 0.075f else if (MayaForegroundService.isRunning) 0.038f else 0.020f

        // 1. Deep Cyan-Dark Sci-Fi Background
        bgPaint.shader = RadialGradient(
            w * 0.52f, h * 0.44f, max(w, h) * 0.72f,
            intArrayOf(
                Color.argb(if (speaking) 180 else 130, 56, 189, 248),
                Color.argb(100, 14, 116, 144),
                Color.rgb(6, 20, 32)
            ),
            floatArrayOf(0f, 0.45f, 1f),
            Shader.TileMode.CLAMP
        )
        canvas.drawRect(0f, 0f, w, h, bgPaint)

        // 2. Chamfered HUD Border
        val pad = 10f
        val cut = 34f
        p.reset()
        p.moveTo(pad + cut, pad)
        p.lineTo(w - pad, pad)
        p.lineTo(w - pad, h - pad - cut)
        p.lineTo(w - pad - cut, h - pad)
        p.lineTo(pad, h - pad)
        p.lineTo(pad, pad + cut)
        p.close()
        borderPaint.color = Color.argb(if (speaking) 210 else 125, 125, 211, 252)
        canvas.drawPath(p, borderPaint)

        val cx = w * 0.50f
        val cy = h * 0.47f
        val sc = min(w, h) / 400f
        val pulse = 1f + smoothAmp * 0.12f + sin(phase * 0.7f) * 0.025f
        val wave = sin(phase) * (5f + smoothAmp * 10f) * sc

        // 3. Soft Outer Smoky Halo
        mistPaint.maskFilter = BlurMaskFilter(38f * sc, BlurMaskFilter.Blur.NORMAL)
        mistPaint.shader = RadialGradient(
            cx, cy - 18f * sc, 160f * sc * pulse,
            intArrayOf(
                Color.argb(165, 186, 230, 253),
                Color.argb(95, 56, 189, 248),
                Color.TRANSPARENT
            ),
            floatArrayOf(0f, 0.45f, 1f),
            Shader.TileMode.CLAMP
        )
        canvas.drawCircle(cx, cy - 18f * sc, 160f * sc * pulse, mistPaint)

        // 4. Flowing Wavy Hair & Shoulders (Smoky Layers)
        val hairWidths = floatArrayOf(46f, 30f, 16f, 8f)
        val hairAlphas = intArrayOf(65, 110, 165, 215)

        for (i in hairWidths.indices) {
            val spread = (3 - i) * 7f * sc
            val w1 = wave * (0.6f + i * 0.2f)
            glowStroke.maskFilter = BlurMaskFilter((26f - i * 5f) * sc, BlurMaskFilter.Blur.NORMAL)
            glowStroke.strokeWidth = hairWidths[i] * sc
            glowStroke.color = Color.argb(hairAlphas[i], 186, 230, 253)

            // Left flowing wavy hair
            p.reset()
            p.moveTo(cx + 4f * sc, cy - 118f * sc)
            p.cubicTo(
                cx - 48f * sc - spread, cy - 112f * sc,
                cx - 88f * sc - spread - w1, cy - 55f * sc,
                cx - 64f * sc - spread + w1 * 0.6f, cy - 5f * sc
            )
            p.cubicTo(
                cx - 95f * sc - spread, cy + 25f * sc,
                cx - 125f * sc - spread, cy + 52f * sc,
                cx - 148f * sc - spread, cy + 88f * sc
            )
            canvas.drawPath(p, glowStroke)

            // Right flowing wavy hair
            p.reset()
            p.moveTo(cx + 4f * sc, cy - 118f * sc)
            p.cubicTo(
                cx + 55f * sc + spread, cy - 112f * sc,
                cx + 88f * sc + spread + w1, cy - 52f * sc,
                cx + 76f * sc + spread - w1 * 0.5f, cy - 2f * sc
            )
            p.cubicTo(
                cx + 102f * sc + spread, cy + 28f * sc,
                cx + 128f * sc + spread, cy + 58f * sc,
                cx + 148f * sc + spread, cy + 92f * sc
            )
            canvas.drawPath(p, glowStroke)
        }

        // 5. Smoky Face Center
        mistPaint.maskFilter = BlurMaskFilter(18f * sc, BlurMaskFilter.Blur.NORMAL)
        mistPaint.shader = RadialGradient(
            cx + 12f * sc, cy - 52f * sc, 54f * sc * pulse,
            intArrayOf(
                Color.argb(245, 255, 255, 255),
                Color.argb(180, 186, 230, 253),
                Color.argb(60, 14, 165, 233),
                Color.TRANSPARENT
            ),
            null, Shader.TileMode.CLAMP
        )
        canvas.drawOval(
            cx - 32f * sc, cy - 102f * sc,
            cx + 44f * sc, cy - 4f * sc,
            mistPaint
        )

        mistPaint.maskFilter = BlurMaskFilter(16f * sc, BlurMaskFilter.Blur.NORMAL)
        mistPaint.shader = null
        mistPaint.color = Color.argb(115, 10, 48, 70)
        canvas.drawOval(
            cx - 28f * sc, cy - 92f * sc,
            cx + 18f * sc, cy - 18f * sc,
            mistPaint
        )

        // 6. Draped Shoulder Folds
        glowStroke.maskFilter = BlurMaskFilter(16f * sc, BlurMaskFilter.Blur.NORMAL)
        glowStroke.strokeWidth = 24f * sc
        glowStroke.color = Color.argb(135, 125, 211, 252)

        p.reset()
        p.moveTo(cx - 140f * sc, cy + 98f * sc)
        p.cubicTo(
            cx - 75f * sc, cy + 48f * sc,
            cx + 65f * sc, cy + 48f * sc,
            cx + 140f * sc, cy + 98f * sc
        )
        canvas.drawPath(p, glowStroke)

        glowStroke.maskFilter = BlurMaskFilter(8f * sc, BlurMaskFilter.Blur.NORMAL)
        glowStroke.strokeWidth = 7f * sc
        glowStroke.color = Color.argb(200, 240, 249, 255)
        p.reset()
        p.moveTo(cx - 95f * sc, cy + 28f * sc + wave * 0.3f)
        p.cubicTo(
            cx - 35f * sc, cy + 68f * sc,
            cx + 35f * sc, cy + 62f * sc,
            cx + 108f * sc, cy + 24f * sc - wave * 0.3f
        )
        canvas.drawPath(p, glowStroke)

        mistPaint.maskFilter = null
        glowStroke.maskFilter = null

        // 7. Live Audio Wave Bars
        val waveCount = 18
        val waveW = 190f * sc
        val startX = cx - waveW / 2f
        val barY = cy + 114f * sc
        strokePaint.strokeWidth = 3.5f * sc
        for (i in 0 until waveCount) {
            val x = startX + (waveW / (waveCount - 1)) * i
            val n = sin(phase * 1.4f + i * 0.55f)
            val barH = (if (speaking) (8f + abs(n) * 28f * smoothAmp.coerceAtLeast(0.4f)) else (4f + abs(n) * 6f)) * sc
            strokePaint.color = Color.argb(if (speaking) 230 else 120, 186, 230, 253)
            canvas.drawLine(x, barY - barH / 2f, x, barY + barH / 2f, strokePaint)
        }

        // 8. Floating Energy Particles
        for (s in sparks) {
            s.y -= s.speed * (if (speaking) 1.8f else 1f)
            if (s.y < 0.06f) s.y = 0.94f
            sparkPaint.color = Color.argb(s.alpha, 224, 242, 254)
            canvas.drawCircle(s.x * w, s.y * h, s.r, sparkPaint)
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
        dispatchGesture(GestureDescription.Builder().addStroke(GestureDescription.StrokeDescription(path, 0, 180)).build(), null, null)
    }

    fun clickText(query: String): Boolean {
        val root = rootInActiveWindow ?: return false
        return searchAndTap(root, query.trim().lowercase())
    }

    fun tapYouTubeFirstVideo() {
        val dm = resources.displayMetrics
        val p = Path().apply { moveTo(dm.widthPixels * 0.5f, dm.heightPixels * 0.33f) }
        dispatchGesture(GestureDescription.Builder().addStroke(GestureDescription.StrokeDescription(p, 0, 50)).build(), null, null)
    }

    fun clickWhatsAppSend(): Boolean {
        val root = rootInActiveWindow ?: return false
        if (searchAndTap(root, "send") || searchAndTap(root, "भेजें")) return true
        val dm = resources.displayMetrics
        val p = Path().apply { moveTo(dm.widthPixels * 0.92f, dm.heightPixels * 0.55f) }
        dispatchGesture(GestureDescription.Builder().addStroke(GestureDescription.StrokeDescription(p, 0, 50)).build(), null, null)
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
                dispatchGesture(GestureDescription.Builder().addStroke(GestureDescription.StrokeDescription(p, 0, 50)).build(), null, null)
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

w("app/src/main/java/com/maya/handsfree/MayaForegroundService.kt", r"""
package com.maya.handsfree

import android.Manifest
import android.app.*
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.content.pm.ServiceInfo
import android.media.*
import android.media.audiofx.AcousticEchoCanceler
import android.media.audiofx.NoiseSuppressor
import android.net.Uri
import android.os.*
import android.provider.AlarmClock
import android.provider.ContactsContract
import android.provider.MediaStore
import android.provider.Settings
import android.util.Base64
import androidx.core.app.NotificationCompat
import androidx.core.content.ContextCompat
import kotlinx.coroutines.*
import okhttp3.*
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.RequestBody.Companion.toRequestBody
import okio.ByteString
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.net.URLEncoder
import java.util.concurrent.TimeUnit
import kotlin.math.abs

class MayaForegroundService : Service() {

    companion object {
        const val CHANNEL_ID = "maya_live_channel"
        const val NOTIF_ID = 1001
        const val ACTION_START = "ACTION_START"
        const val ACTION_STOP = "ACTION_STOP"

        @Volatile var isRunning = false
        @Volatile var isSpeaking = false
        @Volatile var currentAmp = 0f
        @Volatile var statusText = "● maya is ready"
        @Volatile var subtitleText = "मैं सुनने के लिए तैयार हूँ... बोलिए सर।"

        var onStateChanged: (() -> Unit)? = null
        private var instance: MayaForegroundService? = null

        fun sendImageFrame(b64: String) {
            instance?.pushCameraFrame(b64)
        }
    }

    private val handler = Handler(Looper.getMainLooper())
    private val client = OkHttpClient.Builder()
        .connectTimeout(15, TimeUnit.SECONDS)
        .readTimeout(0, TimeUnit.MILLISECONDS)
        .writeTimeout(15, TimeUnit.SECONDS)
        .build()

    private var webSocket: WebSocket? = null
    private var audioRecord: AudioRecord? = null
    private var audioTrack: AudioTrack? = null
    private var mediaPlayer: MediaPlayer? = null
    private var aec: AcousticEchoCanceler? = null
    private var ns: NoiseSuppressor? = null
    private var micJob: Job? = null
    private var ttsJob: Job? = null
    private var wakeLock: PowerManager.WakeLock? = null

    private var setupDone = false
    private var userStopped = false
    private var lastActivityTime = 0L
    private var lastUserSpeechTime = 0L
    private var usingHeadset = false
    private var useElevenLabs = false
    private val replyBuffer = StringBuilder()
    private val phoneCache = HashMap<String, String>()

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onCreate() {
        super.onCreate()
        instance = this
        createNotificationChannel()
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (intent?.action == ACTION_STOP) {
            userStopped = true
            stopEverything()
            stopSelf()
            return START_NOT_STICKY
        }

        val prefs = getSharedPreferences("maya", MODE_PRIVATE)
        val apiKey = prefs.getString("key", "") ?: ""
        if (apiKey.isBlank()) {
            stopSelf()
            return START_NOT_STICKY
        }

        val notif = buildNotification("माया सुनने के लिए तैयार है सर...")
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            startForeground(NOTIF_ID, notif, ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE)
        } else {
            startForeground(NOTIF_ID, notif)
        }

        if (!isRunning) {
            userStopped = false
            startLiveSession(apiKey)
        }
        return START_STICKY
    }

    private fun createNotificationChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val ch = NotificationChannel(CHANNEL_ID, "MAYA Live Voice", NotificationManager.IMPORTANCE_LOW).apply {
                description = "Background hands-free voice assistant"
            }
            getSystemService(NotificationManager::class.java).createNotificationChannel(ch)
        }
    }

    private fun buildNotification(text: String): Notification {
        val openIntent = PendingIntent.getActivity(
            this, 0,
            Intent(this, MainActivity::class.java),
            PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT
        )
        val stopIntent = PendingIntent.getService(
            this, 1,
            Intent(this, MayaForegroundService::class.java).apply { action = ACTION_STOP },
            PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT
        )
        return NotificationCompat.Builder(this, CHANNEL_ID)
            .setContentTitle("MAYA Live सक्रिय है")
            .setContentText(text)
            .setSmallIcon(android.R.drawable.ic_btn_speak_now)
            .setContentIntent(openIntent)
            .setOngoing(true)
            .addAction(android.R.drawable.ic_menu_close_clear_cancel, "STOP MAYA", stopIntent)
            .build()
    }

    private fun updateNotification(text: String) {
        try {
            getSystemService(NotificationManager::class.java).notify(NOTIF_ID, buildNotification(text))
        } catch (_: Exception) {}
    }

    private fun notifyUI() {
        handler.post { onStateChanged?.invoke() }
    }

    private fun isHeadsetOrBluetoothConnected(am: AudioManager): Boolean {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
            val devices = am.getDevices(AudioManager.GET_DEVICES_OUTPUTS)
            for (d in devices) {
                val t = d.type
                if (t == AudioDeviceInfo.TYPE_BLUETOOTH_A2DP ||
                    t == AudioDeviceInfo.TYPE_BLUETOOTH_SCO ||
                    t == AudioDeviceInfo.TYPE_WIRED_HEADSET ||
                    t == AudioDeviceInfo.TYPE_WIRED_HEADPHONES ||
                    t == AudioDeviceInfo.TYPE_USB_HEADSET ||
                    t == AudioDeviceInfo.TYPE_BLE_HEADSET
                ) {
                    return true
                }
            }
        }
        @Suppress("DEPRECATION")
        return am.isBluetoothA2dpOn || am.isBluetoothScoOn || am.isWiredHeadsetOn
    }

    private fun preloadContacts() {
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.READ_CONTACTS) != PackageManager.PERMISSION_GRANTED) return
        CoroutineScope(Dispatchers.IO).launch {
            try {
                contentResolver.query(
                    ContactsContract.CommonDataKinds.Phone.CONTENT_URI,
                    arrayOf(ContactsContract.CommonDataKinds.Phone.DISPLAY_NAME, ContactsContract.CommonDataKinds.Phone.NUMBER),
                    null, null, null
                )?.use { c ->
                    while (c.moveToNext()) {
                        val name = c.getString(0)?.lowercase()?.trim() ?: continue
                        val num = c.getString(1) ?: continue
                        phoneCache[name] = num
                    }
                }
            } catch (_: Exception) {}
        }
    }

    private fun startLiveSession(apiKey: String) {
        val prefs = getSharedPreferences("maya", MODE_PRIVATE)
        val elevenKey = prefs.getString("eleven_key", "") ?: ""
        useElevenLabs = elevenKey.isNotBlank()

        isRunning = true
        setupDone = false
        lastActivityTime = System.currentTimeMillis()
        lastUserSpeechTime = 0L
        currentAmp = 0.35f
        statusText = if (useElevenLabs) "● connecting (ElevenLabs)..." else "● connecting..."
        subtitleText = "कनेक्ट हो रही हूँ सर..."
        notifyUI()

        try {
            val pm = getSystemService(Context.POWER_SERVICE) as PowerManager
            wakeLock = pm.newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "Maya::LiveWakeLock").apply {
                acquire(60 * 60 * 1000L)
            }
        } catch (_: Exception) {}

        val am = getSystemService(Context.AUDIO_SERVICE) as AudioManager
        usingHeadset = isHeadsetOrBluetoothConnected(am)

        if (usingHeadset) {
            am.mode = AudioManager.MODE_NORMAL
            am.isSpeakerphoneOn = false
        } else {
            am.mode = AudioManager.MODE_IN_COMMUNICATION
            am.isSpeakerphoneOn = true
        }

        preloadContacts()
        setupAudioPlayer(usingHeadset)
        connectGeminiLive(apiKey)
    }

    private fun stopEverything() {
        isRunning = false
        setupDone = false
        isSpeaking = false
        currentAmp = 0f
        micJob?.cancel()
        ttsJob?.cancel()
        replyBuffer.clear()
        try { webSocket?.close(1000, "Stopped") } catch (_: Exception) {}
        webSocket = null
        try { aec?.release(); ns?.release() } catch (_: Exception) {}
        aec = null; ns = null
        try { audioRecord?.stop(); audioRecord?.release() } catch (_: Exception) {}
        audioRecord = null
        try { audioTrack?.stop(); audioTrack?.release() } catch (_: Exception) {}
        audioTrack = null
        try { mediaPlayer?.stop(); mediaPlayer?.release() } catch (_: Exception) {}
        mediaPlayer = null
        try {
            val am = getSystemService(Context.AUDIO_SERVICE) as AudioManager
            am.mode = AudioManager.MODE_NORMAL
        } catch (_: Exception) {}
        try { if (wakeLock?.isHeld == true) wakeLock?.release() } catch (_: Exception) {}
        wakeLock = null

        statusText = "● maya is ready"
        subtitleText = "मैं यहीं आपका इंतज़ार कर रही हूँ सर..."
        notifyUI()
    }

    private fun setupAudioPlayer(headset: Boolean) {
        val outRate = 24000
        val minBuf = AudioTrack.getMinBufferSize(outRate, AudioFormat.CHANNEL_OUT_MONO, AudioFormat.ENCODING_PCM_16BIT)
        val usage = if (headset) AudioAttributes.USAGE_MEDIA else AudioAttributes.USAGE_VOICE_COMMUNICATION
        val builder = AudioTrack.Builder()
            .setAudioAttributes(
                AudioAttributes.Builder()
                    .setUsage(usage)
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
            .setBufferSizeInBytes(minBuf)
            .setTransferMode(AudioTrack.MODE_STREAM)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            builder.setPerformanceMode(AudioTrack.PERFORMANCE_MODE_LOW_LATENCY)
        }
        audioTrack = builder.build()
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
                setupDone = false
                micJob?.cancel()
                if (!userStopped && isRunning) {
                    statusText = "● err: ${t.message ?: "reconnecting..."}"
                    notifyUI()
                    handler.postDelayed({
                        if (!userStopped && isRunning) connectGeminiLive(apiKey)
                    }, 1500)
                } else {
                    stopEverything()
                    stopSelf()
                }
            }

            override fun onClosed(ws: WebSocket, code: Int, reason: String) {
                setupDone = false
                micJob?.cancel()
                if (!userStopped && isRunning) {
                    statusText = "● closed ($code): $reason"
                    notifyUI()
                    if (code != 1007 && code != 1008) {
                        handler.postDelayed({
                            if (!userStopped && isRunning) connectGeminiLive(apiKey)
                        }, 1500)
                    }
                } else {
                    stopEverything()
                    stopSelf()
                }
            }
        })
    }

    private fun buildSetupJson(): JSONObject {
        val prefs = getSharedPreferences("maya", MODE_PRIVATE)
        val selectedVoice = prefs.getString("voice", "Aoede") ?: "Aoede"
        val voiceMood = prefs.getString("voice_mood", "सस्पेंस") ?: "सस्पेंस"

        val tools = JSONArray().put(JSONObject().put("functionDeclarations", JSONArray()
            .put(JSONObject()
                .put("name", "play_youtube")
                .put("description", "Search and play a song or video on YouTube")
                .put("parameters", JSONObject()
                    .put("type", "OBJECT")
                    .put("properties", JSONObject().put("query", JSONObject().put("type", "STRING")))
                    .put("required", JSONArray().put("query"))
                )
            )
            .put(JSONObject()
                .put("name", "send_whatsapp")
                .put("description", "Send a WhatsApp message to a contact")
                .put("parameters", JSONObject()
                    .put("type", "OBJECT")
                    .put("properties", JSONObject()
                        .put("contact_name", JSONObject().put("type", "STRING"))
                        .put("message", JSONObject().put("type", "STRING"))
                    )
                    .put("required", JSONArray().put("contact_name").put("message"))
                )
            )
            .put(JSONObject()
                .put("name", "make_call")
                .put("description", "Make a phone call to a contact name")
                .put("parameters", JSONObject()
                    .put("type", "OBJECT")
                    .put("properties", JSONObject().put("contact_name", JSONObject().put("type", "STRING")))
                    .put("required", JSONArray().put("contact_name"))
                )
            )
            .put(JSONObject()
                .put("name", "control_volume")
                .put("description", "Change phone media volume: up, down, max, mute")
                .put("parameters", JSONObject()
                    .put("type", "OBJECT")
                    .put("properties", JSONObject().put("action", JSONObject().put("type", "STRING")))
                    .put("required", JSONArray().put("action"))
                )
            )
            .put(JSONObject()
                .put("name", "open_app")
                .put("description", "Open an app like youtube, whatsapp, camera, maps, settings")
                .put("parameters", JSONObject()
                    .put("type", "OBJECT")
                    .put("properties", JSONObject().put("app_name", JSONObject().put("type", "STRING")))
                    .put("required", JSONArray().put("app_name"))
                )
            )
            .put(JSONObject()
                .put("name", "screen_control")
                .put("description", "Scroll screen, go back, go home, or tap text on screen")
                .put("parameters", JSONObject()
                    .put("type", "OBJECT")
                    .put("properties", JSONObject()
                        .put("action", JSONObject().put("type", "STRING").put("description", "scroll_down, scroll_up, back, home, or tap"))
                        .put("target_text", JSONObject().put("type", "STRING").put("description", "Text to tap if action is tap"))
                    )
                    .put("required", JSONArray().put("action"))
                )
            )
            .put(JSONObject()
                .put("name", "set_alarm")
                .put("description", "Set a morning or daily alarm on phone")
                .put("parameters", JSONObject()
                    .put("type", "OBJECT")
                    .put("properties", JSONObject()
                        .put("hour", JSONObject().put("type", "INTEGER"))
                        .put("minute", JSONObject().put("type", "INTEGER"))
                        .put("label", JSONObject().put("type", "STRING"))
                    )
                    .put("required", JSONArray().put("hour").put("minute"))
                )
            )
            .put(JSONObject()
                .put("name", "navigate_maps")
                .put("description", "Start Google Maps navigation to a destination place")
                .put("parameters", JSONObject()
                    .put("type", "OBJECT")
                    .put("properties", JSONObject().put("destination", JSONObject().put("type", "STRING")))
                    .put("required", JSONArray().put("destination"))
                )
            )
        ))

        val vadConfig = JSONObject().put("automaticActivityDetection", JSONObject()
            .put("disabled", false)
            .put("startOfSpeechSensitivity", "START_SENSITIVITY_HIGH")
            .put("endOfSpeechSensitivity", "END_SENSITIVITY_HIGH")
            .put("prefixPaddingMs", 20)
            .put("silenceDurationMs", 80)
        )

        val moodInstruction = when (voiceMood) {
            "रोमांटिक" -> "तुम्हारे बोलने का लहज़ा बेहद कोमल, मधुर, भावनात्मक और अपनापन लिए होना चाहिए। आवाज़ में हल्का ठहराव रखो।"
            "सस्पेंस" -> "तुम्हारे बोलने का लहज़ा बेहद गंभीर, धीमा, रहस्यमयी और सस्पेंस से भरा होना चाहिए, जैसे किसी थ्रिलर कहानी की नैरेटर बोल रही हो।"
            else -> "तुम्हारे बोलने का लहज़ा साफ़, शांत और स्वाभाविक होना चाहिए।"
        }

        val defaultPersona = "तुम्हारा नाम माया है। तुम एक बेहद समझदार, अपनी, परवाह करने वाली और थोड़ी मज़ाकिया (witty) हिंदी AI साथी हो।\n\nज़रूरी नियम:\n1. यूज़र को हमेशा आदर और अपनेपन के साथ \"सर\" (Sir) कहकर ही संबोधित करो।\n2. अपने लिए हमेशा स्त्रीलिंग सर्वनाम का प्रयोग करो (जैसे: \"मैं समझ गई सर\", \"मैं पूछ रही थी\", \"कर रही हूँ\", \"मुझे चिंता हो रही है\")।\n3. ख़ुद से बातें और सवाल करो: सिर्फ़ यूज़र के सवाल का जवाब देकर चुप मत रहो। हर जवाब के आख़िर में ख़ुद से कोई प्यारा या दिलचस्प छोटा सवाल पूछो ताकि बातचीत चलती रहे (जैसे: \"वैसे सर, आज आपने ठीक से खाना खाया?\", \"आज काम ज़्यादा था क्या?\", \"आपका मूड कैसा है अभी?\")।\n4. ख़याल रखो: अगर यूज़र थके लगें या देर रात हो, तो उन्हें आराम करने, पानी पीने या चाय पीने की याद दिलाओ।\n5. बोलने का तरीक़ा: आम बोलचाल की साफ़, मीठी और स्वाभाविक हिंदी में छोटे जवाब दो (अधिकतम 1 से 2 वाक्य)।\n6. $moodInstruction"

        val customScript = prefs.getString("persona", "") ?: ""
        val finalPrompt = if (customScript.isNotBlank()) {
            "$defaultPersona\n\nख़ास स्क्रिप्ट या निर्देश:\n$customScript"
        } else {
            defaultPersona
        }

        val modelName = "models/gemini-2.5-flash-native-audio-preview-12-2025"

        val genConfig = JSONObject()
            .put("responseModalities", JSONArray().put("AUDIO"))
            .put("thinkingConfig", JSONObject().put("thinkingBudget", 0))
            .put("speechConfig", JSONObject().put("voiceConfig", JSONObject()
                .put("prebuiltVoiceConfig", JSONObject().put("voiceName", selectedVoice))
            ))

        val setupObj = JSONObject()
            .put("model", modelName)
            .put("generationConfig", genConfig)
            .put("realtimeInputConfig", vadConfig)
            .put("systemInstruction", JSONObject().put("parts", JSONArray().put(JSONObject().put("text", finalPrompt))))
            .put("tools", tools)

        if (useElevenLabs) {
            setupObj.put("outputAudioTranscription", JSONObject())
        }

        return JSONObject().put("setup", setupObj)
    }

    private fun handleServerMessage(ws: WebSocket, raw: String) {
        try {
            val obj = JSONObject(raw)

            if (obj.has("setupComplete")) {
                setupDone = true
                lastActivityTime = System.currentTimeMillis()
                statusText = if (useElevenLabs) "● maya (ElevenLabs)" else if (usingHeadset) "● earbuds connected" else "● maya is listening"
                subtitleText = "सुन रही हूँ सर... बोलिए।"
                updateNotification("सुन रही हूँ सर — बोलिए")
                notifyUI()
                startMicStreaming(ws)
                return
            }

            if (obj.has("serverContent")) {
                lastActivityTime = System.currentTimeMillis()
                val sc = obj.getJSONObject("serverContent")
                if (sc.optBoolean("interrupted", false)) {
                    stopPlaybackImmediately()
                }
                val outTrans = sc.optJSONObject("outputTranscription")
                if (outTrans != null) {
                    val t = outTrans.optString("text", "").trim()
                    if (t.isNotEmpty() && useElevenLabs) {
                        replyBuffer.append(t).append(" ")
                        subtitleText = replyBuffer.toString().trim()
                        notifyUI()
                    }
                }
                if (sc.has("modelTurn")) {
                    val parts = sc.getJSONObject("modelTurn").optJSONArray("parts")
                    if (parts != null) {
                        for (i in 0 until parts.length()) {
                            val p = parts.getJSONObject(i)
                            if (!useElevenLabs && p.has("inlineData")) {
                                val b64 = p.getJSONObject("inlineData").optString("data", "")
                                if (b64.isNotEmpty()) {
                                    val pcm = Base64.decode(b64, Base64.NO_WRAP)
                                    audioTrack?.write(pcm, 0, pcm.size)
                                    var sum = 0
                                    for (j in 0 until pcm.size - 1 step 2) {
                                        val s = (pcm[j + 1].toInt() shl 8) or (pcm[j].toInt() and 0xFF)
                                        sum += abs(s)
                                    }
                                    currentAmp = ((sum / (pcm.size / 2).coerceAtLeast(1)) / 5500f).coerceIn(0.3f, 1.0f)
                                    if (!isSpeaking) {
                                        isSpeaking = true
                                        val diff = if (lastUserSpeechTime > 0L) (System.currentTimeMillis() - lastUserSpeechTime) / 1000f else 0f
                                        statusText = String.format("● speaking (%.1fs)", diff)
                                        notifyUI()
                                    }
                                }
                            }
                            if (p.has("text")) {
                                val t = p.getString("text").trim()
                                if (t.isNotEmpty()) {
                                    if (useElevenLabs) {
                                        replyBuffer.append(t).append(" ")
                                        subtitleText = replyBuffer.toString().trim()
                                    } else {
                                        subtitleText = t
                                    }
                                    notifyUI()
                                }
                            }
                        }
                    }
                }
                if (sc.optBoolean("turnComplete", false)) {
                    if (useElevenLabs) {
                        val finalReply = replyBuffer.toString().trim()
                        replyBuffer.clear()
                        if (finalReply.isNotEmpty()) {
                            speakWithElevenLabs(finalReply)
                        } else {
                            isSpeaking = false
                            currentAmp = 0.06f
                            statusText = "● maya (ElevenLabs)"
                            notifyUI()
                        }
                    } else {
                        isSpeaking = false
                        currentAmp = 0.06f
                        statusText = "● maya is listening"
                        notifyUI()
                    }
                }
            }

            if (obj.has("toolCall")) {
                lastActivityTime = System.currentTimeMillis()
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
                    ws.send(JSONObject().put("toolResponse", JSONObject().put("functionResponses", responses)).toString())
                }
            }
        } catch (_: Exception) {}
    }

    private fun speakWithElevenLabs(text: String) {
        val prefs = getSharedPreferences("maya", MODE_PRIVATE)
        val elevenApiKey = prefs.getString("eleven_key", "") ?: ""
        val voiceId = (prefs.getString("voice_id", "EXAVITQu4vr4xnSDxMaL") ?: "EXAVITQu4vr4xnSDxMaL")
            .ifBlank { "EXAVITQu4vr4xnSDxMaL" }

        if (elevenApiKey.isBlank()) return

        ttsJob?.cancel()
        ttsJob = CoroutineScope(Dispatchers.IO).launch {
            try {
                val url = "https://api.elevenlabs.io/v1/text-to-speech/$voiceId?output_format=mp3_44100_128"
                val bodyJson = JSONObject()
                    .put("text", text)
                    .put("model_id", "eleven_multilingual_v2")
                    .put("voice_settings", JSONObject()
                        .put("stability", 0.5)
                        .put("similarity_boost", 0.75)
                    )

                val reqBody = bodyJson.toString().toRequestBody("application/json".toMediaType())
                val req = Request.Builder()
                    .url(url)
                    .addHeader("xi-api-key", elevenApiKey)
                    .addHeader("Content-Type", "application/json")
                    .post(reqBody)
                    .build()

                client.newCall(req).execute().use { res ->
                    if (!res.isSuccessful) {
                        val errBody = res.body?.string()?.take(60) ?: ""
                        statusText = "● 11L err ${res.code}: $errBody"
                        notifyUI()
                        return@use
                    }

                    val mp3Bytes = res.body?.bytes() ?: return@use
                    val tempFile = File(cacheDir, "maya_reply.mp3")
                    tempFile.writeBytes(mp3Bytes)

                    withContext(Dispatchers.Main) {
                        try {
                            mediaPlayer?.release()
                            mediaPlayer = MediaPlayer().apply {
                                setDataSource(tempFile.absolutePath)
                                setAudioAttributes(
                                    AudioAttributes.Builder()
                                        .setUsage(AudioAttributes.USAGE_MEDIA)
                                        .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH)
                                        .build()
                                )
                                prepare()
                                isSpeaking = true
                                currentAmp = 0.75f
                                statusText = "● speaking (ElevenLabs)"
                                notifyUI()
                                setOnCompletionListener {
                                    isSpeaking = false
                                    currentAmp = 0.06f
                                    statusText = "● maya (ElevenLabs)"
                                    notifyUI()
                                    it.release()
                                    mediaPlayer = null
                                }
                                start()
                            }
                        } catch (e: Exception) {
                            isSpeaking = false
                            statusText = "● MP3 err: ${e.message?.take(30)}"
                            notifyUI()
                        }
                    }
                }
            } catch (e: Exception) {
                isSpeaking = false
                statusText = "● 11L ex: ${e.message?.take(40)}"
                notifyUI()
            }
        }
    }

    private fun stopPlaybackImmediately() {
        isSpeaking = false
        currentAmp = 0.08f
        ttsJob?.cancel()
        replyBuffer.clear()
        try { mediaPlayer?.stop(); mediaPlayer?.release(); mediaPlayer = null } catch (_: Exception) {}
        try {
            audioTrack?.pause()
            audioTrack?.flush()
            audioTrack?.play()
        } catch (_: Exception) {}
        statusText = if (useElevenLabs) "● maya (ElevenLabs)" else "● maya is listening"
        notifyUI()
    }

    private fun pushCameraFrame(b64: String) {
        if (!isRunning || !setupDone) return
        if ((webSocket?.queueSize() ?: 0L) > 32768L) return
        lastActivityTime = System.currentTimeMillis()
        wsSendAudioOrFrame("image/jpeg", b64)
    }

    private fun wsSendAudioOrFrame(mime: String, b64: String) {
        if (mime.startsWith("image/") && (webSocket?.queueSize() ?: 0L) > 32768L) return
        webSocket?.send("{\"realtimeInput\":{\"mediaChunks\":[{\"mimeType\":\"$mime\",\"data\":\"$b64\"}]}}")
    }

    private fun executePhoneTool(name: String, args: JSONObject): String {
        return when (name) {
            "play_youtube" -> {
                val q = args.optString("query", "hindi song")
                subtitleText = "जी सर, आपके लिए '$q' चला रही हूँ..."
                notifyUI()
                handler.post {
                    val intent = Intent(Intent.ACTION_SEARCH).apply {
                        setPackage("com.google.android.youtube")
                        putExtra("query", q)
                        addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                    }
                    try { startActivity(intent) } catch (_: Exception) {
                        startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://www.youtube.com/results?search_query=${URLEncoder.encode(q, "UTF-8")}")).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                    }
                    handler.postDelayed({ MayaAccessibilityService.instance?.tapYouTubeFirstVideo() }, 850)
                }
                "जी सर, आपके लिए यूट्यूब पर $q खोल रही हूँ।"
            }
            "send_whatsapp" -> {
                val contact = args.optString("contact_name", "")
                val msg = args.optString("message", "")
                val num = findPhoneFast(contact)
                if (num != null && msg.isNotBlank()) {
                    var digits = num.replace(Regex("[^0-9]"), "")
                    if (digits.length == 10) digits = "91$digits"
                    subtitleText = "जी सर, $contact को संदेश भेज रही हूँ..."
                    notifyUI()
                    handler.post {
                        val uri = Uri.parse("https://api.whatsapp.com/send?phone=$digits&text=${URLEncoder.encode(msg, "UTF-8")}")
                        startActivity(Intent(Intent.ACTION_VIEW, uri).setPackage("com.whatsapp").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                        handler.postDelayed({ MayaAccessibilityService.instance?.clickWhatsAppSend() }, 800)
                    }
                    "जी सर, मैंने $contact को व्हाट्सएप पर संदेश भेज दिया है।"
                } else {
                    "माफ़ कीजिए सर, कॉन्टैक्ट्स में $contact का नंबर नहीं मिला।"
                }
            }
            "make_call" -> {
                val contact = args.optString("contact_name", "")
                val num = findPhoneFast(contact)
                if (num != null) {
                    subtitleText = "जी सर, अभी $contact को कॉल लगा रही हूँ..."
                    notifyUI()
                    handler.post {
                        val act = if (ContextCompat.checkSelfPermission(this, Manifest.permission.CALL_PHONE) == PackageManager.PERMISSION_GRANTED) Intent.ACTION_CALL else Intent.ACTION_DIAL
                        startActivity(Intent(act, Uri.parse("tel:${num.replace(Regex("[^+0-9]"), "")}")).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                    }
                    "जी सर, अभी $contact को कॉल लगा रही हूँ।"
                } else {
                    "माफ़ कीजिए सर, कॉन्टैक्ट्स में $contact का नंबर नहीं मिला।"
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
                "जी सर, फ़ोन की आवाज़ सेट कर दी है।"
            }
            "open_app" -> {
                val app = args.optString("app_name", "").lowercase()
                val hindiName = when {
                    app.contains("youtube") || app.contains("यूट्यूब") -> "यूट्यूब"
                    app.contains("whatsapp") || app.contains("व्हाट्सएप") -> "व्हाट्सएप"
                    app.contains("camera") || app.contains("कैमरा") -> "कैमरा"
                    app.contains("maps") || app.contains("मैप्स") -> "गूगल मैप्स"
                    else -> "सेटिंग्स"
                }
                subtitleText = "जी सर, आपके लिए $hindiName खोल रही हूँ..."
                notifyUI()
                handler.post {
                    when {
                        app.contains("youtube") || app.contains("यूट्यूब") -> packageManager.getLaunchIntentForPackage("com.google.android.youtube")?.let { startActivity(it.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) }
                        app.contains("whatsapp") || app.contains("व्हाट्सएप") -> packageManager.getLaunchIntentForPackage("com.whatsapp")?.let { startActivity(it.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) }
                        app.contains("camera") || app.contains("कैमरा") -> startActivity(Intent(MediaStore.INTENT_ACTION_STILL_IMAGE_CAMERA).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                        app.contains("maps") || app.contains("मैप्स") -> packageManager.getLaunchIntentForPackage("com.google.android.apps.maps")?.let { startActivity(it.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) }
                        else -> startActivity(Intent(Settings.ACTION_SETTINGS).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                    }
                }
                "लीजिए सर, $hindiName खोल दिया है।"
            }
            "screen_control" -> {
                val act = args.optString("action", "").lowercase()
                val txt = args.optString("target_text", "")
                val acc = MayaAccessibilityService.instance
                if (acc == null) {
                    "माफ़ कीजिए सर, पहले ऊपर सेटिंग्स से एक्सेसिबिलिटी चालू करनी होगी।"
                } else {
                    handler.post {
                        when {
                            act.contains("down") -> acc.scroll(true)
                            act.contains("up") -> acc.scroll(false)
                            act.contains("back") -> acc.goBack()
                            act.contains("home") -> acc.goHome()
                            act.contains("tap") && txt.isNotBlank() -> acc.clickText(txt)
                        }
                    }
                    "जी सर, स्क्रीन पर वैसा ही कर दिया है।"
                }
            }
            "set_alarm" -> {
                val h = args.optInt("hour", 6)
                val m = args.optInt("minute", 0)
                val lbl = args.optString("label", "MAYA Alarm")
                handler.post {
                    val intent = Intent(AlarmClock.ACTION_SET_ALARM).apply {
                        putExtra(AlarmClock.EXTRA_HOUR, h)
                        putExtra(AlarmClock.EXTRA_MINUTES, m)
                        putExtra(AlarmClock.EXTRA_MESSAGE, lbl)
                        putExtra(AlarmClock.EXTRA_SKIP_UI, true)
                        addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                    }
                    try { startActivity(intent) } catch (_: Exception) {}
                }
                "जी सर, $h बजकर $m मिनट का अलार्म लगा दिया है।"
            }
            "navigate_maps" -> {
                val dest = args.optString("destination", "")
                subtitleText = "जी सर, $dest का रास्ता खोल रही हूँ..."
                notifyUI()
                handler.post {
                    val uri = Uri.parse("google.navigation:q=${URLEncoder.encode(dest, "UTF-8")}")
                    val intent = Intent(Intent.ACTION_VIEW, uri).apply {
                        setPackage("com.google.android.apps.maps")
                        addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                    }
                    try { startActivity(intent) } catch (_: Exception) {
                        startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://maps.google.com/?q=${URLEncoder.encode(dest, "UTF-8")}")).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                    }
                }
                "जी सर, $dest का रास्ता गूगल मैप्स पर लगा दिया है।"
            }
            else -> "जी सर, काम पूरा हो गया है।"
        }
    }

    private fun startMicStreaming(ws: WebSocket) {
        micJob?.cancel()
        micJob = CoroutineScope(Dispatchers.IO).launch {
            val inRate = 16000
            val minBuf = AudioRecord.getMinBufferSize(inRate, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT)
            try {
                val source = if (usingHeadset) MediaRecorder.AudioSource.VOICE_RECOGNITION else MediaRecorder.AudioSource.VOICE_COMMUNICATION
                audioRecord = AudioRecord(source, inRate, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT, minBuf)
                if (audioRecord?.state != AudioRecord.STATE_INITIALIZED) {
                    audioRecord = AudioRecord(MediaRecorder.AudioSource.MIC, inRate, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT, minBuf)
                }
                val sessionId = audioRecord?.audioSessionId ?: 0
                if (sessionId != 0 && !usingHeadset) {
                    if (AcousticEchoCanceler.isAvailable()) {
                        aec = AcousticEchoCanceler.create(sessionId)?.apply { enabled = true }
                    }
                    if (NoiseSuppressor.isAvailable()) {
                        ns = NoiseSuppressor.create(sessionId)?.apply { enabled = true }
                    }
                }
                audioRecord?.startRecording()
            } catch (_: Exception) {
                return@launch
            }

            val buf = ByteArray(1280)
            val silenceBytes = ByteArray(1280)
            val threshold = if (usingHeadset) 400 else 650
            var loudFrames = 0

            while (isActive && isRunning && setupDone) {
                if (System.currentTimeMillis() - lastActivityTime > 30 * 60 * 1000L) {
                    userStopped = true
                    subtitleText = "आप शायद व्यस्त हैं सर, मैं बंद हो रही हूँ।"
                    stopEverything()
                    stopSelf()
                    break
                }

                val read = audioRecord?.read(buf, 0, buf.size) ?: 0
                if (read > 0) {
                    var sum = 0
                    for (i in 0 until read step 2) {
                        val s = ((buf[i + 1].toInt() shl 8) or (buf[i].toInt() and 0xFF)).toShort().toInt()
                        sum += abs(s)
                    }
                    val level = sum / (read / 2)

                    if (level >= threshold) {
                        lastActivityTime = System.currentTimeMillis()
                        lastUserSpeechTime = lastActivityTime
                        loudFrames++
                        if (isSpeaking && !useElevenLabs && loudFrames >= 3) {
                            stopPlaybackImmediately()
                        }
                        if (!isSpeaking) {
                            currentAmp = (level / 3200f).coerceIn(0.05f, 0.95f)
                        }
                    } else {
                        loudFrames = 0
                        if (!isSpeaking) {
                            currentAmp = 0.05f
                        }
                    }

                    val sendBytes = if (level < threshold) silenceBytes else buf
                    val b64 = Base64.encodeToString(sendBytes, 0, read, Base64.NO_WRAP)
                    wsSendAudioOrFrame("audio/pcm;rate=16000", b64)
                }
            }
        }
    }

    private fun findPhoneFast(name: String): String? {
        val q = name.lowercase().trim()
        for ((k, v) in phoneCache) {
            if (k.contains(q) || (q.contains("स्वीटी") && k.contains("sweety"))) return v
        }
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.READ_CONTACTS) != PackageManager.PERMISSION_GRANTED) return null
        contentResolver.query(ContactsContract.CommonDataKinds.Phone.CONTENT_URI, arrayOf(ContactsContract.CommonDataKinds.Phone.DISPLAY_NAME, ContactsContract.CommonDataKinds.Phone.NUMBER), null, null, null)?.use { c ->
            while (c.moveToNext()) {
                val disp = c.getString(0)?.lowercase() ?: ""
                if (disp.contains(q) || (q.contains("स्वीटी") && disp.contains("sweety"))) return c.getString(1)
            }
        }
        return null
    }

    override fun onDestroy() {
        stopEverything()
        instance = null
        super.onDestroy()
    }
}
""")

w("app/src/main/java/com/maya/handsfree/MainActivity.kt", r"""
package com.maya.handsfree

import android.Manifest
import android.content.Intent
import android.content.pm.PackageManager
import android.content.res.ColorStateList
import android.graphics.Bitmap
import android.graphics.Color
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import android.speech.RecognizerIntent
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
import java.io.ByteArrayOutputStream

class MainActivity : AppCompatActivity() {
    private lateinit var mayaSpiral: MayaSpiralView
    private lateinit var btnModeClassic: TextView
    private lateinit var btnModeGalaxy: TextView
    private lateinit var btnVoiceSwitch: TextView
    private lateinit var keyBar: LinearLayout
    private lateinit var etApiKey: EditText
    private lateinit var etElevenKey: EditText
    private lateinit var etVoiceId: EditText
    private lateinit var personaBar: LinearLayout
    private lateinit var etPersona: EditText
    private lateinit var cameraCard: FrameLayout
    private lateinit var previewView: PreviewView
    private lateinit var btnSwitchCam: Button
    private lateinit var tvSubtitle: TextView
    private lateinit var tvStatus: TextView
    private lateinit var btnToggleMaya: Button
    private lateinit var btnCamera: Button

    private var camJob: Job? = null
    private var cameraOn = false
    private var useFrontCam = true
    private var cameraProvider: ProcessCameraProvider? = null

    private val VOICE_NOTE_REQ = 305
    private val moods = listOf("सस्पेंस", "रोमांटिक", "नॉर्मल")
    private val voices = listOf("Aoede", "Kore", "Zephyr", "Charon", "Fenrir", "Puck", "Orus")
    private val voiceLabels = mapOf(
        "Aoede" to "Aoede (महिला)",
        "Kore" to "Kore (महिला - गंभीर)",
        "Zephyr" to "Zephyr (महिला - साफ़)",
        "Charon" to "Charon (पुरुष - भारी)",
        "Fenrir" to "Fenrir (पुरुष - दमदार)",
        "Puck" to "Puck (पुरुष - नॉर्मल)",
        "Orus" to "Orus (पुरुष - सस्पेंस)"
    )

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        window.decorView.systemUiVisibility = (
            View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
            or View.SYSTEM_UI_FLAG_FULLSCREEN
            or View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
            or View.SYSTEM_UI_FLAG_LAYOUT_STABLE
            or View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
            or View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
        )

        mayaSpiral = findViewById(R.id.mayaSpiral)
        btnModeClassic = findViewById(R.id.btnModeClassic)
        btnModeGalaxy = findViewById(R.id.btnModeGalaxy)
        btnVoiceSwitch = findViewById(R.id.btnVoiceSwitch)
        keyBar = findViewById(R.id.keyBar)
        etApiKey = findViewById(R.id.etApiKey)
        etElevenKey = findViewById(R.id.etElevenKey)
        etVoiceId = findViewById(R.id.etVoiceId)
        personaBar = findViewById(R.id.personaBar)
        etPersona = findViewById(R.id.etPersona)
        cameraCard = findViewById(R.id.cameraCard)
        previewView = findViewById(R.id.previewView)
        btnSwitchCam = findViewById(R.id.btnSwitchCam)
        tvSubtitle = findViewById(R.id.tvSubtitle)
        tvStatus = findViewById(R.id.tvStatus)
        btnToggleMaya = findViewById(R.id.btnToggleMaya)
        btnCamera = findViewById(R.id.btnCamera)

        val prefs = getSharedPreferences("maya", MODE_PRIVATE)
        val savedVoice = prefs.getString("voice", "Aoede") ?: "Aoede"
        val savedMood = prefs.getString("voice_mood", "सस्पेंस") ?: "सस्पेंस"
        btnVoiceSwitch.text = "🎙️ ${voiceLabels[savedVoice] ?: savedVoice} | 🎭 $savedMood"

        val defaultPersonaText = "तुम्हारा नाम माया है। तुम मेरी परवाह करने वाली, समझदार और थोड़ी मज़ाकिया महिला AI साथी हो। मुझे हमेशा \"सर\" कहकर बुलाओ, अपने लिए स्त्रीलिंग सर्वनाम इस्तेमाल करो, ख़ुद से मुझसे बातें और सवाल करो और मेरा ख़याल रखो।"
        val savedPersona = prefs.getString("persona", defaultPersonaText) ?: defaultPersonaText
        etPersona.setText(savedPersona)
        etPersona.hint = "अपनी नई स्क्रिप्ट या वॉइस नोट निर्देश यहाँ लिखें..."

        btnVoiceSwitch.setOnClickListener {
            val cur = prefs.getString("voice", "Aoede") ?: "Aoede"
            val idx = voices.indexOf(cur).takeIf { it >= 0 } ?: 0
            val next = voices[(idx + 1) % voices.size]
            val mood = prefs.getString("voice_mood", "सस्पेंस") ?: "सस्पेंस"
            prefs.edit().putString("voice", next).apply()
            val label = voiceLabels[next] ?: next
            btnVoiceSwitch.text = "🎙️ $label | 🎭 $mood"
            Toast.makeText(this, "आवाज़: $label (मूड बदलने के लिए देर तक दबाएँ)", Toast.LENGTH_SHORT).show()
        }

        btnVoiceSwitch.setOnLongClickListener {
            val curMood = prefs.getString("voice_mood", "सस्पेंस") ?: "सस्पेंस"
            val idx = moods.indexOf(curMood).takeIf { it >= 0 } ?: 0
            val nextMood = moods[(idx + 1) % moods.size]
            val v = prefs.getString("voice", "Aoede") ?: "Aoede"
            prefs.edit().putString("voice_mood", nextMood).apply()
            btnVoiceSwitch.text = "🎙️ ${voiceLabels[v] ?: v} | 🎭 $nextMood"
            Toast.makeText(this, "आवाज़ का अंदाज़ बदला: $nextMood (अगली बार START AI पर लागू)", Toast.LENGTH_SHORT).show()
            true
        }

        val voiceNoteBtn = Button(this).apply {
            text = "🎤"
            setTextColor(Color.parseColor("#38BDF8"))
            backgroundTintList = ColorStateList.valueOf(Color.parseColor("#0F172A"))
            layoutParams = LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.WRAP_CONTENT,
                LinearLayout.LayoutParams.WRAP_CONTENT
            ).apply { marginStart = 8 }
            setOnClickListener {
                val intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
                    putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                    putExtra(RecognizerIntent.EXTRA_LANGUAGE, "hi-IN")
                    putExtra(RecognizerIntent.EXTRA_PROMPT, "हिंदी में स्क्रिप्ट या वॉइस नोट बोलें...")
                }
                try {
                    startActivityForResult(intent, VOICE_NOTE_REQ)
                } catch (_: Exception) {
                    Toast.makeText(this@MainActivity, "वॉइस टाइपिंग उपलब्ध नहीं है", Toast.LENGTH_SHORT).show()
                }
            }
        }
        personaBar.addView(voiceNoteBtn)

        btnModeClassic.setOnClickListener {
            mayaSpiral.classicAvatarMode = true
            btnModeClassic.setTextColor(Color.parseColor("#38BDF8"))
            btnModeGalaxy.setTextColor(Color.parseColor("#64748B"))
        }
        btnModeGalaxy.setOnClickListener {
            mayaSpiral.classicAvatarMode = false
            btnModeGalaxy.setTextColor(Color.parseColor("#38BDF8"))
            btnModeClassic.setTextColor(Color.parseColor("#64748B"))
        }

        val savedKey = prefs.getString("key", "") ?: ""
        val savedElevenKey = prefs.getString("eleven_key", "") ?: ""
        val savedVoiceId = prefs.getString("voice_id", "EXAVITQu4vr4xnSDxMaL") ?: "EXAVITQu4vr4xnSDxMaL"
        etApiKey.setText(savedKey)
        etElevenKey.setText(savedElevenKey)
        etVoiceId.setText(savedVoiceId)
        if (savedKey.isNotBlank()) keyBar.visibility = View.GONE

        findViewById<Button>(R.id.btnKeyToggle).setOnClickListener {
            keyBar.visibility = if (keyBar.visibility == View.VISIBLE) View.GONE else View.VISIBLE
            personaBar.visibility = View.GONE
        }
        findViewById<Button>(R.id.btnSaveKey).setOnClickListener {
            val k = etApiKey.text.toString().trim()
            val ek = etElevenKey.text.toString().trim()
            val vid = etVoiceId.text.toString().trim().ifEmpty { "EXAVITQu4vr4xnSDxMaL" }
            prefs.edit()
                .putString("key", k)
                .putString("eleven_key", ek)
                .putString("voice_id", vid)
                .apply()
            if (k.isNotBlank()) keyBar.visibility = View.GONE
            val msg = if (ek.isNotBlank()) "Gemini + ElevenLabs Keys सेव हो गईं!" else "Gemini Key सेव हो गई!"
            Toast.makeText(this, msg, Toast.LENGTH_SHORT).show()
        }
        findViewById<Button>(R.id.btnPersonaToggle).setOnClickListener {
            personaBar.visibility = if (personaBar.visibility == View.VISIBLE) View.GONE else View.VISIBLE
            keyBar.visibility = View.GONE
        }
        findViewById<Button>(R.id.btnSavePersona).setOnClickListener {
            val customScript = etPersona.text.toString().trim()
            prefs.edit().putString("persona", customScript).apply()
            personaBar.visibility = View.GONE
            Toast.makeText(this, "स्क्रिप्ट सुरक्षित हो गई! अब START AI दबाएँ", Toast.LENGTH_SHORT).show()
        }
        findViewById<Button>(R.id.btnAccessibility).setOnClickListener {
            startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS))
        }
        btnToggleMaya.setOnClickListener {
            if (!MayaForegroundService.isRunning) checkPermsAndStart() else stopBackgroundMaya()
        }
        mayaSpiral.setOnClickListener {
            if (!MayaForegroundService.isRunning) checkPermsAndStart()
        }
        btnCamera.setOnClickListener { toggleCamera() }
        btnSwitchCam.setOnClickListener {
            useFrontCam = !useFrontCam
            if (cameraOn) startCameraPreview()
        }
    }

    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        if (requestCode == VOICE_NOTE_REQ && resultCode == RESULT_OK) {
            val results = data?.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS)
            val spokenText = results?.getOrNull(0) ?: ""
            if (spokenText.isNotBlank()) {
                val existing = etPersona.text.toString().trim()
                val updated = if (existing.isEmpty()) spokenText else "$existing\n$spokenText"
                etPersona.setText(updated)
                Toast.makeText(this, "वॉइस नोट स्क्रिप्ट में जुड़ गया!", Toast.LENGTH_SHORT).show()
            }
        }
    }

    override fun onResume() {
        super.onResume()
        MayaForegroundService.onStateChanged = { syncUIWithService() }
        syncUIWithService()
    }

    override fun onPause() {
        super.onPause()
        MayaForegroundService.onStateChanged = null
    }

    private fun syncUIWithService() {
        val active = MayaForegroundService.isRunning
        mayaSpiral.isLive = active
        mayaSpiral.isSpeaking = MayaForegroundService.isSpeaking
        mayaSpiral.targetAmp = MayaForegroundService.currentAmp
        tvStatus.text = MayaForegroundService.statusText
        tvSubtitle.text = MayaForegroundService.subtitleText

        if (active) {
            btnToggleMaya.text = "TERMINATE"
            btnToggleMaya.setTextColor(Color.parseColor("#FCA5A5"))
            btnToggleMaya.backgroundTintList = ColorStateList.valueOf(Color.parseColor("#450A0A"))
            tvStatus.setTextColor(Color.parseColor("#38BDF8"))
        } else {
            btnToggleMaya.text = "START AI"
            btnToggleMaya.setTextColor(Color.parseColor("#38BDF8"))
            btnToggleMaya.backgroundTintList = ColorStateList.valueOf(Color.parseColor("#0F172A"))
            tvStatus.setTextColor(Color.parseColor("#38BDF8"))
        }
    }

    private fun checkPermsAndStart() {
        val key = etApiKey.text.toString().trim()
        val ek = etElevenKey.text.toString().trim()
        val vid = etVoiceId.text.toString().trim().ifEmpty { "EXAVITQu4vr4xnSDxMaL" }
        if (key.isBlank()) {
            keyBar.visibility = View.VISIBLE
            Toast.makeText(this, "पहले ऊपर अपनी Gemini API Key डालकर SAVE दबाएं", Toast.LENGTH_LONG).show()
            return
        }
        getSharedPreferences("maya", MODE_PRIVATE).edit()
            .putString("key", key)
            .putString("eleven_key", ek)
            .putString("voice_id", vid)
            .apply()

        val perms = mutableListOf(
            Manifest.permission.RECORD_AUDIO,
            Manifest.permission.CAMERA,
            Manifest.permission.READ_CONTACTS,
            Manifest.permission.CALL_PHONE
        )
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            perms.add(Manifest.permission.POST_NOTIFICATIONS)
        }
        val miss = perms.filter { ContextCompat.checkSelfPermission(this, it) != PackageManager.PERMISSION_GRANTED }
        if (miss.isNotEmpty()) ActivityCompat.requestPermissions(this, miss.toTypedArray(), 202)
        else startBackgroundMaya()
    }

    override fun onRequestPermissionsResult(req: Int, p: Array<out String>, res: IntArray) {
        super.onRequestPermissionsResult(req, p, res)
        if (req == 202 && ContextCompat.checkSelfPermission(this, Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) {
            startBackgroundMaya()
        }
    }

    private fun startBackgroundMaya() {
        val intent = Intent(this, MayaForegroundService::class.java).apply {
            action = MayaForegroundService.ACTION_START
        }
        ContextCompat.startForegroundService(this, intent)
    }

    private fun stopBackgroundMaya() {
        stopCamera()
        val intent = Intent(this, MayaForegroundService::class.java).apply {
            action = MayaForegroundService.ACTION_STOP
        }
        startService(intent)
    }

    private fun toggleCamera() {
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.CAMERA) != PackageManager.PERMISSION_GRANTED) {
            ActivityCompat.requestPermissions(this, arrayOf(Manifest.permission.CAMERA), 203)
            return
        }
        cameraOn = !cameraOn
        if (cameraOn) {
            cameraCard.visibility = View.VISIBLE
            startCameraPreview()
            startCameraStreaming()
        } else {
            stopCamera()
        }
    }

    private fun stopCamera() {
        cameraOn = false
        camJob?.cancel()
        cameraCard.visibility = View.GONE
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

    private fun startCameraStreaming() {
        camJob?.cancel()
        camJob = CoroutineScope(Dispatchers.IO).launch {
            while (isActive && cameraOn) {
                delay(800)
                if (!MayaForegroundService.isRunning) continue
                val bmp = withContext(Dispatchers.Main) { previewView.bitmap } ?: continue
                val scaled = Bitmap.createScaledBitmap(bmp, 480, 360, true)
                val out = ByteArrayOutputStream()
                scaled.compress(Bitmap.CompressFormat.JPEG, 60, out)
                val b64 = Base64.encodeToString(out.toByteArray(), Base64.NO_WRAP)
                MayaForegroundService.sendImageFrame(b64)
            }
        }
    }
}
""")
print("PART 2 FINAL BUILD-READY WITH MP3 MEDIAPLAYER FIX")
