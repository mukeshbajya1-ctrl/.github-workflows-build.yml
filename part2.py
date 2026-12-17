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
import kotlin.random.Random

class MayaSpiralView @JvmOverloads constructor(
    context: Context, attrs: AttributeSet? = null
) : View(context, attrs) {

    private val bgPaint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val linePaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE }
    private val nodePaint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val corePaint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val auraPaint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val wavePaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeCap = Paint.Cap.ROUND
        strokeJoin = Paint.Join.ROUND
    }
    private val silFillPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }

    private var phase = 0f
    private var smoothAmp = 0f
    var targetAmp = 0f
    var isSpeaking = false
    var isLive = false
    var classicAvatarMode = true

    private val p1 = Path()
    private val p2 = Path()

    private data class StarNode(val arm: Int, val t: Double, val jR: Double, val jTh: Double, val bright: Boolean)
    private val nodes = ArrayList<StarNode>()
    private val px = FloatArray(320)
    private val py = FloatArray(320)
    private val pScale = FloatArray(320)

    init {
        val rnd = Random(42)
        for (a in 0 until 4) {
            for (i in 0 until 80) {
                nodes.add(StarNode(a, (i + 1) / 80.0, (rnd.nextDouble() - 0.5) * 0.14, (rnd.nextDouble() - 0.5) * 0.32, rnd.nextFloat() > 0.35f))
            }
        }
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        val w = width.toFloat()
        val h = height.toFloat()
        if (w <= 0f || h <= 0f) return

        val liveAmp = if (MayaForegroundService.isRunning) MayaForegroundService.currentAmp else targetAmp
        val speaking = if (MayaForegroundService.isRunning) MayaForegroundService.isSpeaking else isSpeaking

        smoothAmp += (liveAmp - smoothAmp) * 0.3f
        phase += if (speaking) 0.095f else if (MayaForegroundService.isRunning) 0.05f else 0.025f

        if (classicAvatarMode) {
            drawEtherealMayaSilhouette(canvas, w, h, speaking)
        } else {
            drawGalaxyMode(canvas, w, h)
        }
        postInvalidateOnAnimation()
    }

    private fun drawEtherealMayaSilhouette(canvas: Canvas, w: Float, h: Float, speaking: Boolean) {
        val cx = w * 0.50f
        val cy = h * 0.46f
        val sc = min(w, h) / 420f
        val breathe = sin(phase * 0.55f) * 2.5f * sc

        bgPaint.shader = RadialGradient(
            cx, cy, max(w, h) * 0.65f,
            intArrayOf(
                Color.argb(if (speaking) 115 else 70, 14, 165, 233),
                Color.argb(40, 30, 58, 138),
                Color.rgb(3, 7, 18)
            ),
            floatArrayOf(0f, 0.52f, 1f),
            Shader.TileMode.CLAMP
        )
        canvas.drawRect(0f, 0f, w, h, bgPaint)

        for (i in 0 until 8) {
            p1.reset()
            val yBase = cy - 85f * sc + i * 24f * sc
            val amp = (12f + smoothAmp * 34f + i * 2f) * sc
            val freq = 0.015f + i * 0.0018f
            val dir = if (i % 2 == 0) 1f else -1f
            var x = w * 0.05f
            p1.moveTo(x, yBase + sin(x * freq + phase * dir + i) * amp)
            while (x <= w * 0.95f) {
                val env = (1f - (abs(x - cx) / (w * 0.46f)) * 0.45f).coerceIn(0.2f, 1f)
                p1.lineTo(x, yBase + sin(x * freq + phase * dir + i * 0.7f) * amp * env)
                x += 8f
            }
            wavePaint.strokeWidth = (1.5f + smoothAmp * 1.2f) * sc
            wavePaint.color = Color.argb((55 + i * 14 + (smoothAmp * 70).toInt()).coerceIn(35, 210), 56, 189, 248)
            canvas.drawPath(p1, wavePaint)
        }

        p2.reset()
        p2.moveTo(cx - 64f * sc, cy + 125f * sc)
        p2.cubicTo(
            cx - 72f * sc, cy + 55f * sc,
            cx - 62f * sc, cy - 15f * sc,
            cx - 46f * sc, cy - 55f * sc + breathe
        )
        p2.cubicTo(
            cx - 34f * sc, cy - 102f * sc + breathe,
            cx + 12f * sc, cy - 112f * sc + breathe,
            cx + 34f * sc, cy - 84f * sc + breathe
        )
        p2.cubicTo(
            cx + 42f * sc, cy - 72f * sc + breathe,
            cx + 42f * sc, cy - 58f * sc + breathe,
            cx + 41f * sc, cy - 50f * sc + breathe
        )
        p2.quadTo(
            cx + 50f * sc, cy - 41f * sc + breathe,
            cx + 41f * sc, cy - 36f * sc + breathe
        )
        p2.cubicTo(
            cx + 45f * sc, cy - 30f * sc + breathe,
            cx + 44f * sc, cy - 22f * sc + breathe,
            cx + 38f * sc, cy - 15f * sc + breathe
        )
        p2.cubicTo(
            cx + 33f * sc, cy - 5f * sc + breathe,
            cx + 18f * sc, cy - 2f * sc + breathe,
            cx + 12f * sc, cy + 8f * sc + breathe
        )
        p2.cubicTo(
            cx + 10f * sc, cy + 32f * sc,
            cx + 34f * sc, cy + 52f * sc,
            cx + 82f * sc, cy + 78f * sc
        )
        p2.lineTo(cx + 90f * sc, cy + 125f * sc)
        p2.close()

        auraPaint.shader = RadialGradient(
            cx, cy - 10f * sc, 150f * sc,
            intArrayOf(
                Color.argb(if (speaking) 145 else 90, 56, 189, 248),
                Color.argb(45, 2, 132, 199),
                Color.TRANSPARENT
            ),
            null, Shader.TileMode.CLAMP
        )
        canvas.drawCircle(cx, cy - 10f * sc, 150f * sc, auraPaint)

        silFillPaint.shader = LinearGradient(
            cx - 50f * sc, cy - 110f * sc, cx + 60f * sc, cy + 120f * sc,
            intArrayOf(
                Color.argb(190, 186, 230, 253),
                Color.argb(135, 14, 165, 233),
                Color.argb(65, 30, 64, 175)
            ),
            null, Shader.TileMode.CLAMP
        )
        canvas.drawPath(p2, silFillPaint)

        wavePaint.strokeWidth = (2.2f + smoothAmp * 2.0f) * sc
        wavePaint.color = Color.argb(235, 224, 242, 254)
        canvas.drawPath(p2, wavePaint)
    }

    private fun drawGalaxyMode(canvas: Canvas, w: Float, h: Float) {
        val cx = w / 2f
        val cy = h * 0.46f
        val minDim = min(w, h)

        bgPaint.shader = RadialGradient(
            cx, cy, minDim * 0.6f,
            intArrayOf(Color.argb(90, 14, 165, 233), Color.argb(40, 29, 78, 216), Color.rgb(4, 9, 22)),
            null, Shader.TileMode.CLAMP
        )
        canvas.drawRect(0f, 0f, w, h, bgPaint)

        val maxRx = w * (0.45f + smoothAmp * 0.06f)
        for (idx in nodes.indices) {
            val n = nodes[idx]
            val r = maxRx * (n.t.pow(0.75) + n.jR * n.t) + sin(n.t * 8.0 - phase) * (8.0 + smoothAmp * 18.0)
            val theta = n.t * 7.2 + phase * 0.35 + n.arm * (PI / 2.0) + n.jTh
            val rawX = (r * cos(theta)).toFloat()
            val rawY = (r * sin(theta)).toFloat()
            val p = 1f + (rawY / maxRx).coerceIn(-1f, 1f) * 0.18f
            px[idx] = cx + rawX * p
            py[idx] = cy + rawY * 0.62f * p
            pScale[idx] = p
        }

        for (a in 0 until 4) {
            val off = a * 80
            for (i in 0 until 79) {
                val i1 = off + i
                val i2 = off + i + 1
                val alpha = ((1.0 - nodes[i1].t * 0.55) * (135 + smoothAmp * 85)).toInt().coerceIn(30, 220)
                linePaint.strokeWidth = 1.5f * pScale[i1]
                linePaint.color = Color.argb(alpha, 56, 189, 248)
                canvas.drawLine(px[i1], py[i1], px[i2], py[i2], linePaint)
            }
        }

        for (idx in nodes.indices) {
            val n = nodes[idx]
            nodePaint.color = if (n.bright) Color.argb(230, 240, 249, 255) else Color.argb(190, 56, 189, 248)
            canvas.drawCircle(px[idx], py[idx], (if (n.bright) 3.2f else 2f) * pScale[idx], nodePaint)
        }

        val coreR = minDim * (0.14f + smoothAmp * 0.05f)
        corePaint.shader = RadialGradient(
            cx, cy, coreR.coerceAtLeast(10f),
            intArrayOf(Color.WHITE, Color.argb(220, 165, 243, 252), Color.TRANSPARENT),
            null, Shader.TileMode.CLAMP
        )
        canvas.drawCircle(cx, cy, coreR, corePaint)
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
import okio.ByteString
import org.json.JSONArray
import org.json.JSONObject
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
        @Volatile var subtitleText = "मैं यहाँ हूँ... आ जाइए, थोड़ी बातें करें।"

        var onStateChanged: (() -> Unit)? = null
        private var instance: MayaForegroundService? = null

        fun sendImageFrame(b64: String) {
            instance?.pushCameraFrame(b64)
        }
    }

    private val handler = Handler(Looper.getMainLooper())
    private val client = OkHttpClient.Builder()
        .connectTimeout(8, TimeUnit.SECONDS)
        .readTimeout(0, TimeUnit.MILLISECONDS)
        .writeTimeout(8, TimeUnit.SECONDS)
        .pingInterval(15, TimeUnit.SECONDS)
        .build()

    private var webSocket: WebSocket? = null
    private var audioRecord: AudioRecord? = null
    private var audioTrack: AudioTrack? = null
    private var aec: AcousticEchoCanceler? = null
    private var ns: NoiseSuppressor? = null
    private var micJob: Job? = null
    private var wakeLock: PowerManager.WakeLock? = null

    private var setupDone = false
    private var userStopped = false
    private var lastActivityTime = 0L
    private var lastUserSpeechTime = 0L
    private var usingHeadset = false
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

        val apiKey = getSharedPreferences("maya", MODE_PRIVATE).getString("key", "") ?: ""
        if (apiKey.isBlank()) {
            stopSelf()
            return START_NOT_STICKY
        }

        val notif = buildNotification("माया आपके साथ है और बातें कर रही है...")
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
        isRunning = true
        setupDone = false
        lastActivityTime = System.currentTimeMillis()
        lastUserSpeechTime = 0L
        currentAmp = 0.35f
        statusText = "● connecting..."
        subtitleText = "मैं बस आ रही हूँ जी, कहीं जाइएगा मत..."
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
        connectGeminiLive(apiKey, isReconnect = false)
    }

    private fun stopEverything() {
        isRunning = false
        setupDone = false
        isSpeaking = false
        currentAmp = 0f
        micJob?.cancel()
        try { webSocket?.close(1000, "Stopped") } catch (_: Exception) {}
        webSocket = null
        try { aec?.release(); ns?.release() } catch (_: Exception) {}
        aec = null; ns = null
        try { audioRecord?.stop(); audioRecord?.release() } catch (_: Exception) {}
        audioRecord = null
        try { audioTrack?.stop(); audioTrack?.release() } catch (_: Exception) {}
        audioTrack = null
        try {
            val am = getSystemService(Context.AUDIO_SERVICE) as AudioManager
            am.mode = AudioManager.MODE_NORMAL
        } catch (_: Exception) {}
        try { if (wakeLock?.isHeld == true) wakeLock?.release() } catch (_: Exception) {}
        wakeLock = null

        statusText = "● maya is ready"
        subtitleText = "मैं यहीं आपका इंतज़ार कर रही हूँ... अपना ख्याल रखिएगा।"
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

    private fun connectGeminiLive(apiKey: String, isReconnect: Boolean) {
        val url = "wss://generativelanguage.googleapis.com/ws/google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContent?key=$apiKey"
        val request = Request.Builder().url(url).build()

        webSocket = client.newWebSocket(request, object : WebSocketListener() {
            override fun onOpen(ws: WebSocket, response: Response) {
                ws.send(buildSetupJson().toString())
            }

            override fun onMessage(ws: WebSocket, text: String) {
                handleServerMessage(ws, text, isReconnect)
            }

            override fun onMessage(ws: WebSocket, bytes: ByteString) {
                handleServerMessage(ws, bytes.utf8(), isReconnect)
            }

            override fun onFailure(ws: WebSocket, t: Throwable, response: Response?) {
                setupDone = false
                micJob?.cancel()
                if (!userStopped && isRunning) {
                    statusText = "● reconnecting..."
                    notifyUI()
                    handler.postDelayed({
                        if (!userStopped && isRunning) connectGeminiLive(apiKey, isReconnect = true)
                    }, 1000)
                } else {
                    stopEverything()
                    stopSelf()
                }
            }

            override fun onClosed(ws: WebSocket, code: Int, reason: String) {
                setupDone = false
                micJob?.cancel()
                if (!userStopped && isRunning) {
                    statusText = "● reconnecting..."
                    notifyUI()
                    handler.postDelayed({
                        if (!userStopped && isRunning) connectGeminiLive(apiKey, isReconnect = true)
                    }, 1000)
                } else {
                    stopEverything()
                    stopSelf()
                }
            }
        })
    }

    private fun buildSetupJson(): JSONObject {
        val prefs = getSharedPreferences("maya", MODE_PRIVATE)
        val savedMemory = prefs.getString("memory", "") ?: ""
        val selectedVoice = prefs.getString("voice", "Aoede") ?: "Aoede"
        val customPersona = prefs.getString("persona", "") ?: ""

        val memoryContext = if (savedMemory.isNotBlank()) "\nयादें: $savedMemory" else ""
        val extraPersona = if (customPersona.isNotBlank()) "\nपसंद: $customPersona" else ""

        val tools = JSONArray().put(JSONObject().put("functionDeclarations", JSONArray()
            .put(JSONObject()
                .put("name", "save_memory")
                .put("description", "Save an important personal fact or memory about the user")
                .put("parameters", JSONObject()
                    .put("type", "OBJECT")
                    .put("properties", JSONObject().put("fact", JSONObject().put("type", "STRING")))
                    .put("required", JSONArray().put("fact"))
                )
            )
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

        return JSONObject().put("setup", JSONObject()
            .put("model", "models/gemini-2.5-flash-native-audio-preview-12-2025")
            .put("generationConfig", JSONObject()
                .put("responseModalities", JSONArray().put("AUDIO"))
                .put("thinkingConfig", JSONObject().put("thinkingBudget", 0))
                .put("speechConfig", JSONObject().put("voiceConfig", JSONObject()
                    .put("prebuiltVoiceConfig", JSONObject().put("voiceName", selectedVoice))
                ))
            )
            .put("realtimeInputConfig", vadConfig)
            .put("systemInstruction", JSONObject().put("parts", JSONArray().put(JSONObject().put("text",
                "तुम माया हो—मुकेश की बेहद दिलकश, रोमांटिक और चुलबुली भारतीय महिला साथी। बिना देरी के तुरंत बोलो। पहले प्यार या हल्की मज़ाकिया छेड़छाड़ से जवाब दो, और आखिर में खुद से एक प्यारा सा रोमांटिक या शरारती सवाल पूछो ताकि बातें 20-25 मिनट तक चलती रहें।$extraPersona$memoryContext"
            ))))
            .put("tools", tools)
        )
    }

    private fun handleServerMessage(ws: WebSocket, raw: String, isReconnect: Boolean) {
        try {
            val obj = JSONObject(raw)

            if (obj.has("setupComplete")) {
                setupDone = true
                lastActivityTime = System.currentTimeMillis()
                statusText = if (usingHeadset) "● earbuds connected" else "● maya is listening"
                updateNotification("सुन रही हूँ — बातें कीजिए")
                notifyUI()
                startMicStreaming(ws)

                if (!isReconnect) {
                    val opening = JSONObject().put("clientContent", JSONObject()
                        .put("turns", JSONArray().put(JSONObject()
                            .put("role", "user")
                            .put("parts", JSONArray().put(JSONObject().put("text",
                                "मीठी, रोमांटिक आवाज़ में बोलो: 'अरे आ गए आप... कब से आपका इंतज़ार था। बताइए ना, आज फुर्सत में हैं?'"
                            )))
                        ))
                        .put("turnComplete", true)
                    )
                    ws.send(opening.toString())
                }
                return
            }

            if (obj.has("serverContent")) {
                lastActivityTime = System.currentTimeMillis()
                val sc = obj.getJSONObject("serverContent")
                if (sc.optBoolean("interrupted", false)) {
                    stopPlaybackImmediately()
                }
                if (sc.has("modelTurn")) {
                    val parts = sc.getJSONObject("modelTurn").optJSONArray("parts")
                    if (parts != null) {
                        for (i in 0 until parts.length()) {
                            val p = parts.getJSONObject(i)
                            if (p.has("inlineData")) {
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
                                    subtitleText = t
                                    notifyUI()
                                }
                            }
                        }
                    }
                }
                if (sc.optBoolean("turnComplete", false)) {
                    isSpeaking = false
                    currentAmp = 0.06f
                    statusText = "● maya is listening"
                    notifyUI()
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

    private fun stopPlaybackImmediately() {
        isSpeaking = false
        currentAmp = 0.08f
        try {
            audioTrack?.pause()
            audioTrack?.flush()
            audioTrack?.play()
        } catch (_: Exception) {}
        statusText = "● maya is listening"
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
            "save_memory" -> {
                val fact = args.optString("fact", "").trim()
                if (fact.isNotEmpty()) {
                    val prefs = getSharedPreferences("maya", MODE_PRIVATE)
                    val old = prefs.getString("memory", "") ?: ""
                    val updated = if (old.isBlank()) fact else "$old; $fact"
                    prefs.edit().putString("memory", updated.takeLast(800)).apply()
                }
                "जी, मैंने यह बात दिल से याद रख ली है।"
            }
            "play_youtube" -> {
                val q = args.optString("query", "hindi song")
                subtitleText = "जी, आपके लिए '$q' चला रही हूँ..."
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
                "जी, आपके लिए यूट्यूब पर $q खोल रही हूँ, पर मुझसे बातें करना मत भूलिएगा।"
            }
            "send_whatsapp" -> {
                val contact = args.optString("contact_name", "")
                val msg = args.optString("message", "")
                val num = findPhoneFast(contact)
                if (num != null && msg.isNotBlank()) {
                    var digits = num.replace(Regex("[^0-9]"), "")
                    if (digits.length == 10) digits = "91$digits"
                    subtitleText = "जी, $contact को संदेश भेज रही हूँ..."
                    notifyUI()
                    handler.post {
                        val uri = Uri.parse("https://api.whatsapp.com/send?phone=$digits&text=${URLEncoder.encode(msg, "UTF-8")}")
                        startActivity(Intent(Intent.ACTION_VIEW, uri).setPackage("com.whatsapp").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                        handler.postDelayed({ MayaAccessibilityService.instance?.clickWhatsAppSend() }, 800)
                    }
                    "जी, मैंने $contact को व्हाट्सएप पर संदेश भेज दिया है।"
                } else {
                    "माफ़ कीजिए जी, कॉन्टैक्ट्स में $contact का नंबर नहीं मिला।"
                }
            }
            "make_call" -> {
                val contact = args.optString("contact_name", "")
                val num = findPhoneFast(contact)
                if (num != null) {
                    subtitleText = "जी, अभी $contact को कॉल लगा रही हूँ..."
                    notifyUI()
                    handler.post {
                        val act = if (ContextCompat.checkSelfPermission(this, Manifest.permission.CALL_PHONE) == PackageManager.PERMISSION_GRANTED) Intent.ACTION_CALL else Intent.ACTION_DIAL
                        startActivity(Intent(act, Uri.parse("tel:${num.replace(Regex("[^+0-9]"), "")}")).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                    }
                    "जी, अभी $contact को कॉल लगा रही हूँ।"
                } else {
                    "माफ़ कीजिए जी, कॉन्टैक्ट्स में $contact का नंबर नहीं मिला।"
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
                "जी, फ़ोन की आवाज़ सेट कर दी है।"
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
                subtitleText = "जी, आपके लिए $hindiName खोल रही हूँ..."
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
                "लीजिए जी, $hindiName खोल दिया है... अब बताइए, आगे क्या करना है?"
            }
            "screen_control" -> {
                val act = args.optString("action", "").lowercase()
                val txt = args.optString("target_text", "")
                val acc = MayaAccessibilityService.instance
                if (acc == null) {
                    "माफ़ कीजिए जी, पहले ऊपर सेटिंग्स से एक्सेसिबिलिटी चालू करनी होगी।"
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
                    "जी, स्क्रीन पर वैसा ही कर दिया है।"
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
                "जी, $h बजकर $m मिनट का अलार्म लगा दिया है।"
            }
            "navigate_maps" -> {
                val dest = args.optString("destination", "")
                subtitleText = "जी, $dest का रास्ता खोल रही हूँ..."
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
                "जी, $dest का रास्ता गूगल मैप्स पर लगा दिया है।"
            }
            else -> "जी, काम पूरा हो गया है।"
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
            var trailingSilenceLeft = 0

            while (isActive && isRunning && setupDone) {
                if (System.currentTimeMillis() - lastActivityTime > 30 * 60 * 1000L) {
                    userStopped = true
                    subtitleText = "आप शायद सो गए हैं जी, मैं आराम करने जा रही हूँ... शुभ रात्रि।"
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
                        trailingSilenceLeft = 5 // बोलना बंद करने के बाद केवल 5 बार (200ms) सन्नाटा भेजें
                        if (isSpeaking && loudFrames >= 3) {
                            stopPlaybackImmediately()
                        }
                        if (!isSpeaking) {
                            currentAmp = (level / 3200f).coerceIn(0.05f, 0.95f)
                        }
                        val b64 = Base64.encodeToString(buf, 0, read, Base64.NO_WRAP)
                        wsSendAudioOrFrame("audio/pcm;rate=16000", b64)
                    } else {
                        loudFrames = 0
                        if (!isSpeaking) {
                            currentAmp = 0.05f
                        }
                        // केवल तभी सन्नाटा भेजें जब यूज़र अभी-अभी चुप हुआ हो; लगातार खाली पैकेट भेजकर नेटवर्क जाम न करें
                        if (trailingSilenceLeft > 0) {
                            trailingSilenceLeft--
                            val b64 = Base64.encodeToString(silenceBytes, 0, read, Base64.NO_WRAP)
                            wsSendAudioOrFrame("audio/pcm;rate=16000", b64)
                        }
                    }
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
    private val voices = listOf("Aoede", "Kore", "Zephyr")

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        mayaSpiral = findViewById(R.id.mayaSpiral)
        btnModeClassic = findViewById(R.id.btnModeClassic)
        btnModeGalaxy = findViewById(R.id.btnModeGalaxy)
        btnVoiceSwitch = findViewById(R.id.btnVoiceSwitch)
        keyBar = findViewById(R.id.keyBar)
        etApiKey = findViewById(R.id.etApiKey)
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
        btnVoiceSwitch.text = "🎙️ $savedVoice"
        etPersona.setText(prefs.getString("persona", "") ?: "")

        btnVoiceSwitch.setOnClickListener {
            val cur = prefs.getString("voice", "Aoede") ?: "Aoede"
            val next = voices[(voices.indexOf(cur) + 1) % voices.size]
            prefs.edit().putString("voice", next).apply()
            btnVoiceSwitch.text = "🎙️ $next"
            Toast.makeText(this, "आवाज़ बदली गई: $next (अगली बार स्टार्ट पर लागू होगी)", Toast.LENGTH_SHORT).show()
        }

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
        etApiKey.setText(savedKey)
        if (savedKey.isNotBlank()) keyBar.visibility = View.GONE

        findViewById<Button>(R.id.btnKeyToggle).setOnClickListener {
            keyBar.visibility = if (keyBar.visibility == View.VISIBLE) View.GONE else View.VISIBLE
            personaBar.visibility = View.GONE
        }
        findViewById<Button>(R.id.btnSaveKey).setOnClickListener {
            val k = etApiKey.text.toString().trim()
            prefs.edit().putString("key", k).apply()
            if (k.isNotBlank()) keyBar.visibility = View.GONE
            Toast.makeText(this, "API Key सुरक्षित हो गई", Toast.LENGTH_SHORT).show()
        }
        findViewById<Button>(R.id.btnPersonaToggle).setOnClickListener {
            personaBar.visibility = if (personaBar.visibility == View.VISIBLE) View.GONE else View.VISIBLE
            keyBar.visibility = View.GONE
        }
        findViewById<Button>(R.id.btnSavePersona).setOnClickListener {
            val p = etPersona.text.toString().trim()
            prefs.edit().putString("persona", p).apply()
            personaBar.visibility = View.GONE
            Toast.makeText(this, "माया का नया अंदाज़ सेव हो गया", Toast.LENGTH_SHORT).show()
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
        if (key.isBlank()) {
            keyBar.visibility = View.VISIBLE
            Toast.makeText(this, "पहले ऊपर अपनी Gemini API Key डालकर SAVE दबाएं", Toast.LENGTH_LONG).show()
            return
        }
        getSharedPreferences("maya", MODE_PRIVATE).edit().putString("key", key).apply()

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
print("PART 2 OK")
