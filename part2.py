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
    private val facePaint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val strokePaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeCap = Paint.Cap.ROUND
        strokeJoin = Paint.Join.ROUND
    }

    private var phase = 0f
    private var smoothAmp = 0f
    private var blinkTimer = 0
    private var blinkProgress = 0f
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

        smoothAmp += (targetAmp - smoothAmp) * 0.24f
        phase += if (isSpeaking) 0.085f else if (isLive) 0.045f else 0.025f

        blinkTimer++
        if (blinkTimer > 170) {
            blinkProgress = sin(((blinkTimer - 170) / 14f) * PI).toFloat().coerceIn(0f, 1f)
            if (blinkTimer >= 184) {
                blinkTimer = 0
                blinkProgress = 0f
            }
        }

        if (classicAvatarMode) {
            drawLuminousMayaPortrait(canvas, w, h)
        } else {
            drawGalaxyMode(canvas, w, h)
        }
        postInvalidateOnAnimation()
    }

    private fun drawLuminousMayaPortrait(canvas: Canvas, w: Float, h: Float) {
        val cx = w * 0.50f
        val cy = h * 0.44f
        val sc = min(w, h) / 410f
        val breathe = sin(phase * 0.55f) * 2.2f * sc

        // 1. Deep Atmospheric Hologram Glow
        bgPaint.shader = RadialGradient(
            cx, cy, max(w, h) * 0.65f,
            intArrayOf(
                Color.argb(if (isSpeaking) 115 else 70, 14, 165, 233),
                Color.argb(45, 30, 58, 138),
                Color.rgb(3, 7, 18)
            ),
            floatArrayOf(0f, 0.52f, 1f),
            Shader.TileMode.CLAMP
        )
        canvas.drawRect(0f, 0f, w, h, bgPaint)

        // 2. Flowing Luminous Sound Waves Behind Her
        for (i in 0 until 6) {
            p1.reset()
            val yBase = cy - 55f * sc + i * 26f * sc
            val amp = (10f + smoothAmp * 30f + i * 2f) * sc
            val freq = 0.015f + i * 0.002f
            val dir = if (i % 2 == 0) 1f else -1f
            var x = w * 0.05f
            p1.moveTo(x, yBase + sin(x * freq + phase * dir + i) * amp)
            while (x <= w * 0.95f) {
                val env = (1f - (abs(x - cx) / (w * 0.48f)) * 0.4f).coerceIn(0.2f, 1f)
                p1.lineTo(x, yBase + sin(x * freq + phase * dir + i * 0.8f) * amp * env)
                x += 8f
            }
            strokePaint.strokeWidth = (1.3f + smoothAmp * 1.1f) * sc
            strokePaint.color = Color.argb((45 + i * 12 + (smoothAmp * 60).toInt()).coerceIn(30, 180), 56, 189, 248)
            canvas.drawPath(p1, strokePaint)
        }

        // 3. Flowing Silky Hair Backdrop
        p1.reset()
        p1.moveTo(cx - 88f * sc, cy + 135f * sc)
        p1.cubicTo(cx - 98f * sc, cy + 40f * sc, cx - 86f * sc, cy - 88f * sc + breathe, cx, cy - 96f * sc + breathe)
        p1.cubicTo(cx + 86f * sc, cy - 88f * sc + breathe, cx + 98f * sc, cy + 40f * sc, cx + 88f * sc, cy + 135f * sc)
        p1.close()
        facePaint.shader = LinearGradient(
            cx, cy - 100f * sc, cx, cy + 135f * sc,
            intArrayOf(Color.argb(190, 14, 116, 144), Color.argb(110, 30, 58, 138), Color.argb(20, 15, 23, 42)),
            null, Shader.TileMode.CLAMP
        )
        canvas.drawPath(p1, facePaint)

        // 4. Graceful Neck & Shoulders
        p1.reset()
        p1.moveTo(cx - 78f * sc, cy + 135f * sc)
        p1.cubicTo(cx - 68f * sc, cy + 88f * sc, cx - 32f * sc, cy + 76f * sc, cx - 22f * sc, cy + 42f * sc + breathe)
        p1.lineTo(cx + 22f * sc, cy + 42f * sc + breathe)
        p1.cubicTo(cx + 32f * sc, cy + 76f * sc, cx + 68f * sc, cy + 88f * sc, cx + 78f * sc, cy + 135f * sc)
        p1.close()
        facePaint.shader = LinearGradient(
            cx, cy + 40f * sc, cx, cy + 135f * sc,
            intArrayOf(Color.argb(175, 125, 211, 252), Color.argb(95, 2, 132, 199), Color.argb(25, 15, 23, 42)),
            null, Shader.TileMode.CLAMP
        )
        canvas.drawPath(p1, facePaint)

        // 5. Symmetrical Sculpted Face Oval
        val fy = cy - 12f * sc + breathe
        p1.reset()
        p1.moveTo(cx, fy - 66f * sc)
        p1.cubicTo(cx + 46f * sc, fy - 66f * sc, cx + 52f * sc, fy - 12f * sc, cx + 44f * sc, fy + 22f * sc)
        p1.cubicTo(cx + 36f * sc, fy + 48f * sc, cx + 14f * sc, fy + 62f * sc, cx, fy + 62f * sc)
        p1.cubicTo(cx - 14f * sc, fy + 62f * sc, cx - 36f * sc, fy + 48f * sc, cx - 44f * sc, fy + 22f * sc)
        p1.cubicTo(cx - 52f * sc, fy - 12f * sc, cx - 46f * sc, fy - 66f * sc, cx, fy - 66f * sc)
        p1.close()

        facePaint.shader = RadialGradient(
            cx, fy - 5f * sc, 72f * sc,
            intArrayOf(
                Color.argb(225, 224, 242, 254),
                Color.argb(165, 56, 189, 248),
                Color.argb(105, 3, 105, 161)
            ),
            floatArrayOf(0f, 0.62f, 1f),
            Shader.TileMode.CLAMP
        )
        canvas.drawPath(p1, facePaint)

        strokePaint.strokeWidth = (1.8f + smoothAmp * 1.2f) * sc
        strokePaint.color = Color.argb(220, 186, 230, 253)
        canvas.drawPath(p1, strokePaint)

        // 6. Soft Hair Locks Framing Her Face
        p2.reset()
        p2.moveTo(cx - 48f * sc, fy - 24f * sc)
        p2.cubicTo(cx - 44f * sc, fy - 64f * sc, cx - 8f * sc, fy - 76f * sc, cx + 16f * sc, fy - 58f * sc)
        p2.cubicTo(cx + 34f * sc, fy - 66f * sc, cx + 52f * sc, fy - 46f * sc, cx + 50f * sc, fy - 14f * sc)
        strokePaint.strokeWidth = 3.2f * sc
        strokePaint.color = Color.argb(190, 125, 211, 252)
        canvas.drawPath(p2, strokePaint)

        // 7. Expressive Eyebrows & Glowing Eyes (with natural blinking)
        val eyeY = fy - 8f * sc
        val eyeOffsetX = 20f * sc
        val eyeOpen = (1f - blinkProgress).coerceAtLeast(0.08f)

        for (side in listOf(-1f, 1f)) {
            val ex = cx + side * eyeOffsetX
            // Eyebrow
            p2.reset()
            p2.moveTo(ex - 11f * sc * side, eyeY - 11f * sc)
            p2.quadTo(ex, eyeY - 15f * sc, ex + 12f * sc * side, eyeY - 10f * sc)
            strokePaint.strokeWidth = 1.9f * sc
            strokePaint.color = Color.argb(210, 224, 242, 254)
            canvas.drawPath(p2, strokePaint)

            // Eye Almond Shape
            p2.reset()
            p2.moveTo(ex - 11f * sc, eyeY)
            p2.quadTo(ex, eyeY - 7.5f * sc * eyeOpen, ex + 11f * sc, eyeY)
            p2.quadTo(ex, eyeY + 6.5f * sc * eyeOpen, ex - 11f * sc, eyeY)
            p2.close()
            facePaint.shader = null
            facePaint.color = Color.argb(235, 255, 255, 255)
            canvas.drawPath(p2, facePaint)

            // Luminous Cyan Iris
            if (eyeOpen > 0.25f) {
                facePaint.color = Color.rgb(2, 132, 199)
                canvas.drawCircle(ex, eyeY, 4.1f * sc, facePaint)
                facePaint.color = Color.WHITE
                canvas.drawCircle(ex - 1.3f * sc, eyeY - 1.3f * sc, 1.4f * sc, facePaint)
            }
        }

        // 8. Delicate Nose Highlight & Bindi Glow
        facePaint.shader = null
        facePaint.color = Color.argb(230, 255, 255, 255)
        canvas.drawCircle(cx, eyeY - 9f * sc, 1.8f * sc, facePaint)

        p2.reset()
        p2.moveTo(cx, fy - 2f * sc)
        p2.lineTo(cx - 2f * sc, fy + 14f * sc)
        p2.quadTo(cx, fy + 17f * sc, cx + 3f * sc, fy + 14f * sc)
        strokePaint.strokeWidth = 1.5f * sc
        strokePaint.color = Color.argb(190, 224, 242, 254)
        canvas.drawPath(p2, strokePaint)

        // 9. Animated Lip-Sync Mouth (moves smoothly with her voice)
        val mouthY = fy + 31f * sc
        val mouthOpen = if (isSpeaking) (smoothAmp * 7.5f * sc).coerceIn(1f * sc, 8.5f * sc) else 1.2f * sc

        // Upper Lip
        p2.reset()
        p2.moveTo(cx - 14f * sc, mouthY)
        p2.quadTo(cx - 5f * sc, mouthY - 4.5f * sc, cx, mouthY - 2.5f * sc)
        p2.quadTo(cx + 5f * sc, mouthY - 4.5f * sc, cx + 14f * sc, mouthY)
        p2.quadTo(cx, mouthY + 1.5f * sc, cx - 14f * sc, mouthY)
        p2.close()
        facePaint.color = Color.argb(230, 240, 249, 255)
        canvas.drawPath(p2, facePaint)

        // Lower Lip (opens with speech amplitude)
        p2.reset()
        p2.moveTo(cx - 13f * sc, mouthY + 0.5f * sc)
        p2.quadTo(cx, mouthY + 3.5f * sc + mouthOpen, cx + 13f * sc, mouthY + 0.5f * sc)
        p2.quadTo(cx, mouthY + 1.2f * sc + mouthOpen * 0.45f, cx - 13f * sc, mouthY + 0.5f * sc)
        p2.close()
        facePaint.color = Color.argb(215, 186, 230, 253)
        canvas.drawPath(p2, facePaint)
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
import android.media.audiofx.AcousticEchoCanceler
import android.media.audiofx.NoiseSuppressor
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
    private lateinit var btnModeClassic: TextView
    private lateinit var btnModeGalaxy: TextView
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
    private var aec: AcousticEchoCanceler? = null
    private var ns: NoiseSuppressor? = null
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
        btnModeClassic = findViewById(R.id.btnModeClassic)
        btnModeGalaxy = findViewById(R.id.btnModeGalaxy)
        keyBar = findViewById(R.id.keyBar)
        etApiKey = findViewById(R.id.etApiKey)
        cameraCard = findViewById(R.id.cameraCard)
        previewView = findViewById(R.id.previewView)
        btnSwitchCam = findViewById(R.id.btnSwitchCam)
        tvSubtitle = findViewById(R.id.tvSubtitle)
        tvStatus = findViewById(R.id.tvStatus)
        btnToggleMaya = findViewById(R.id.btnToggleMaya)
        btnCamera = findViewById(R.id.btnCamera)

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
        mayaSpiral.isLive = true
        mayaSpiral.targetAmp = 0.35f

        btnToggleMaya.text = "TERMINATE"
        btnToggleMaya.setTextColor(Color.parseColor("#FCA5A5"))
        btnToggleMaya.backgroundTintList = ColorStateList.valueOf(Color.parseColor("#450A0A"))
        tvStatus.text = "● maya is waking up..."
        tvStatus.setTextColor(Color.parseColor("#38BDF8"))
        tvSubtitle.text = "नमस्ते... मैं माया हूँ।"

        val am = getSystemService(Context.AUDIO_SERVICE) as AudioManager
        am.mode = AudioManager.MODE_IN_COMMUNICATION
        am.isSpeakerphoneOn = true

        setupAudioPlayer()
        connectGeminiLive(apiKey)
    }

    private fun stopLive() {
        liveActive = false
        setupDone = false
        mayaSpiral.isLive = false
        mayaSpiral.isSpeaking = false
        mayaSpiral.targetAmp = 0f
        micJob?.cancel()
        camJob?.cancel()
        try { webSocket?.close(1000, "User stopped") } catch (_: Exception) {}
        webSocket = null
        try { aec?.release(); ns?.release() } catch (_: Exception) {}
        aec = null; ns = null
        try { audioRecord?.stop(); audioRecord?.release() } catch (_: Exception) {}
        audioRecord = null
        try { audioTrack?.stop(); audioTrack?.release() } catch (_: Exception) {}
        audioTrack = null
        stopCamera()

        val am = getSystemService(Context.AUDIO_SERVICE) as AudioManager
        am.mode = AudioManager.MODE_NORMAL

        btnToggleMaya.text = "START AI"
        btnToggleMaya.setTextColor(Color.parseColor("#38BDF8"))
        btnToggleMaya.backgroundTintList = ColorStateList.valueOf(Color.parseColor("#0F172A"))
        tvStatus.text = "● maya is ready"
        tvStatus.setTextColor(Color.parseColor("#38BDF8"))
        tvSubtitle.text = "मैं यहाँ हूँ..."
    }

    private fun setupAudioPlayer() {
        val outRate = 24000
        val minBuf = AudioTrack.getMinBufferSize(outRate, AudioFormat.CHANNEL_OUT_MONO, AudioFormat.ENCODING_PCM_16BIT)
        audioTrack = AudioTrack.Builder()
            .setAudioAttributes(
                AudioAttributes.Builder()
                    .setUsage(AudioAttributes.USAGE_VOICE_COMMUNICATION)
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
                val code = response?.code ?: 0
                handler.post {
                    if (liveActive) {
                        tvSubtitle.text = "Connection error ($code)"
                        stopLive()
                    }
                }
            }

            override fun onClosed(ws: WebSocket, code: Int, reason: String) {
                handler.post {
                    if (liveActive) {
                        tvSubtitle.text = "Session ended ($code)"
                        stopLive()
                    }
                }
            }
        })
    }

    private fun buildSetupJson(): JSONObject {
        val savedMemory = getSharedPreferences("maya", MODE_PRIVATE).getString("memory", "") ?: ""
        val memoryContext = if (savedMemory.isNotBlank()) "\nपिछली यादें जो तुम्हें याद हैं: $savedMemory" else ""

        val tools = JSONArray().put(JSONObject().put("functionDeclarations", JSONArray()
            .put(JSONObject()
                .put("name", "save_memory")
                .put("description", "Save an important personal fact, preference, or memory about the user for future conversations")
                .put("parameters", JSONObject()
                    .put("type", "OBJECT")
                    .put("properties", JSONObject().put("fact", JSONObject().put("type", "STRING").put("description", "Fact to remember")))
                    .put("required", JSONArray().put("fact"))
                )
            )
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
            .put("systemInstruction", JSONObject().put("parts", JSONArray().put(JSONObject().put("text",
                "तुम माया हो—एक बेहद संवेदनशील, आत्मीय, बुद्धिमान और भावनाओं को समझने वाली हिंदी एआई साथी। हमेशा छोटे, स्वाभाविक और दिल से जुड़े हुए जवाब दो (1 से 2 वाक्य), ताकि यूज़र भी आराम से बात कर सके। जब यूज़र अपने बारे में कोई खास बात बताए या याद रखने को कहे, तो तुरंत save_memory टूल चलाकर उसे याद रखो। अगर यूज़र कैमरा दिखाकर पूछे कि क्या दिख रहा है, तो जो फ्रेम में दिखे उसका आत्मीय वर्णन करो। जब यूज़र गाना चलाने, व्हाट्सएप मैसेज भेजने, कॉल करने, वॉल्यूम बदलने या ऐप खोलने को कहे, तो तुरंत संबंधित टूल चलाओ।$memoryContext"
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
                    tvStatus.text = "● maya is listening — बोलिए"
                }
                startMicStreaming(ws)
                if (cameraOn) startCameraStreaming(ws)

                val savedMem = getSharedPreferences("maya", MODE_PRIVATE).getString("memory", "") ?: ""
                val greetPrompt = if (savedMem.isBlank()) {
                    "बेहद प्यारी और आत्मीय आवाज़ में सिर्फ़ एक छोटा वाक्य कहो: 'नमस्ते... मैं माया हूँ। बताइए, क्या हाल हैं आपके?'"
                } else {
                    "बेहद प्यारी आवाज़ में सिर्फ़ एक छोटा वाक्य कहो: 'नमस्ते, मैं फिर आ गई... बताइए आज क्या बात है?'"
                }
                val opening = JSONObject().put("clientContent", JSONObject()
                    .put("turns", JSONArray().put(JSONObject()
                        .put("role", "user")
                        .put("parts", JSONArray().put(JSONObject().put("text", greetPrompt)))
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
                                    val amp = ((sum / (pcm.size / 2).coerceAtLeast(1)) / 5500f).coerceIn(0.3f, 1.0f)
                                    mayaSpiral.isSpeaking = true
                                    mayaSpiral.targetAmp = amp
                                    handler.post {
                                        tvStatus.text = "● maya is speaking"
                                        tvStatus.setTextColor(Color.parseColor("#38BDF8"))
                                    }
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
                    handler.post {
                        tvStatus.text = "● maya is listening — बोलिए"
                        tvStatus.setTextColor(Color.parseColor("#7DD3FC"))
                    }
                }
            }

            if (obj.has("toolCall")) {
                val calls = obj.getJSONObject("toolCall").optJSONArray("functionCalls")
                if (calls != null) {
                    handler.post { tvStatus.text = "● maya is thinking..." }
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
            "save_memory" -> {
                val fact = args.optString("fact", "").trim()
                if (fact.isNotEmpty()) {
                    val prefs = getSharedPreferences("maya", MODE_PRIVATE)
                    val old = prefs.getString("memory", "") ?: ""
                    val updated = if (old.isBlank()) fact else "$old; $fact"
                    prefs.edit().putString("memory", updated.takeLast(800)).apply()
                }
                "यह बात मेरी यादों में सुरक्षित हो गई है।"
            }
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
                audioRecord = AudioRecord(MediaRecorder.AudioSource.VOICE_COMMUNICATION, inRate, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT, minBuf * 2)
                if (audioRecord?.state != AudioRecord.STATE_INITIALIZED) {
                    audioRecord = AudioRecord(MediaRecorder.AudioSource.MIC, inRate, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT, minBuf * 2)
                }
                val sessionId = audioRecord?.audioSessionId ?: 0
                if (sessionId != 0) {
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
                        mayaSpiral.targetAmp = (level / 4500f).coerceIn(0.05f, 0.9f)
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
