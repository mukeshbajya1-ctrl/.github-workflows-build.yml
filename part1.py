import os, textwrap

def w(p, c):
    if os.path.dirname(p): os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(textwrap.dedent(c).lstrip("\n"))

w("settings.gradle.kts", """
pluginManagement { repositories { google(); mavenCentral(); gradlePluginPortal() } }
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories { google(); mavenCentral() }
}
rootProject.name = "MAYA_HandsFree"
include(":app")
""")

w("build.gradle.kts", """
plugins {
    id("com.android.application") version "8.2.2" apply false
    id("org.jetbrains.kotlin.android") version "1.9.22" apply false
}
""")

w("gradle.properties", "org.gradle.jvmargs=-Xmx2048m\nandroid.useAndroidX=true\nkotlin.code.style=official\n")

w("app/build.gradle.kts", """
plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}
android {
    namespace = "com.maya.handsfree"
    compileSdk = 34
    defaultConfig {
        applicationId = "com.maya.handsfree"
        minSdk = 24
        targetSdk = 34
        versionCode = 5
        versionName = "5.0-NeuralGalaxy"
    }
    compileOptions { sourceCompatibility = JavaVersion.VERSION_17; targetCompatibility = JavaVersion.VERSION_17 }
    kotlinOptions { jvmTarget = "17" }
}
dependencies {
    implementation("androidx.core:core-ktx:1.12.0")
    implementation("androidx.appcompat:appcompat:1.6.1")
    implementation("com.google.android.material:material:1.11.0")
    implementation("com.squareup.okhttp3:okhttp:4.12.0")
    implementation("org.jetbrains.kotlinx:kotlinx-coroutines-android:1.7.3")
    implementation("androidx.camera:camera-core:1.3.1")
    implementation("androidx.camera:camera-camera2:1.3.1")
    implementation("androidx.camera:camera-lifecycle:1.3.1")
    implementation("androidx.camera:camera-view:1.3.1")
}
""")

w("app/src/main/AndroidManifest.xml", """
<manifest xmlns:android="http://schemas.android.com/apk/res/android">
    <uses-permission android:name="android.permission.INTERNET" />
    <uses-permission android:name="android.permission.RECORD_AUDIO" />
    <uses-permission android:name="android.permission.CAMERA" />
    <uses-permission android:name="android.permission.READ_CONTACTS" />
    <uses-permission android:name="android.permission.CALL_PHONE" />
    <uses-permission android:name="android.permission.MODIFY_AUDIO_SETTINGS" />
    <uses-feature android:name="android.hardware.camera" android:required="false" />
    <queries>
        <package android:name="com.google.android.youtube" />
        <package android:name="com.whatsapp" />
        <package android:name="com.android.chrome" />
        <package android:name="com.google.android.apps.maps" />
        <intent><action android:name="android.intent.action.MAIN" /><category android:name="android.intent.category.LAUNCHER" /></intent>
    </queries>
    <application android:label="MAYA Live" android:theme="@style/Theme.MaterialComponents.DayNight.NoActionBar">
        <activity android:name=".MainActivity" android:exported="true" android:screenOrientation="portrait">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
        <service android:name=".MayaAccessibilityService" android:permission="android.permission.BIND_ACCESSIBILITY_SERVICE" android:exported="true">
            <intent-filter><action android:name="android.accessibilityservice.AccessibilityService" /></intent-filter>
            <meta-data android:name="android.accessibilityservice" android:resource="@xml/acc_config" />
        </service>
    </application>
</manifest>
""")

w("app/src/main/res/xml/acc_config.xml", """
<accessibility-service xmlns:android="http://schemas.android.com/apk/res/android"
    android:accessibilityEventTypes="typeAllMask"
    android:accessibilityFeedbackType="feedbackGeneric"
    android:canPerformGestures="true"
    android:canRetrieveWindowContent="true"
    android:notificationTimeout="100" />
""")

w("app/src/main/res/drawable/card_bg.xml", """
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#CC0B1120" />
    <corners android:radius="16dp" />
    <stroke android:width="1dp" android:color="#3338BDF8" />
</shape>
""")

w("app/src/main/res/layout/activity_main.xml", """
<FrameLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent" android:layout_height="match_parent"
    android:background="#030712">

    <com.maya.handsfree.MayaSpiralView
        android:id="@+id/mayaSpiral"
        android:layout_width="match_parent"
        android:layout_height="match_parent" />

    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="match_parent"
        android:orientation="vertical"
        android:padding="14dp">

        <LinearLayout
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:orientation="horizontal"
            android:gravity="center_vertical">
            <TextView
                android:id="@+id/tvStatus"
                android:layout_width="0dp"
                android:layout_height="wrap_content"
                android:layout_weight="1"
                android:text="● TAP GALAXY TO WAKE"
                android:textColor="#64748B"
                android:textSize="11sp"
                android:letterSpacing="0.16" />
            <Button
                android:id="@+id/btnCamera"
                android:layout_width="40dp"
                android:layout_height="36dp"
                android:text="📷"
                android:textSize="13sp"
                android:padding="0dp"
                android:backgroundTint="#221E293B"
                android:layout_marginEnd="6dp" />
            <Button
                android:id="@+id/btnKeyToggle"
                android:layout_width="40dp"
                android:layout_height="36dp"
                android:text="🔑"
                android:textSize="13sp"
                android:padding="0dp"
                android:backgroundTint="#221E293B"
                android:layout_marginEnd="6dp" />
            <Button
                android:id="@+id/btnAccessibility"
                android:layout_width="40dp"
                android:layout_height="36dp"
                android:text="⚙️"
                android:textSize="13sp"
                android:padding="0dp"
                android:backgroundTint="#221E293B" />
        </LinearLayout>

        <LinearLayout
            android:id="@+id/keyBar"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:orientation="horizontal"
            android:background="@drawable/card_bg"
            android:padding="6dp"
            android:layout_marginTop="8dp">
            <EditText
                android:id="@+id/etApiKey"
                android:layout_width="0dp"
                android:layout_height="38dp"
                android:layout_weight="1"
                android:hint="Gemini API Key यहाँ पेस्ट करें"
                android:textColor="#FFFFFF"
                android:textColorHint="#64748B"
                android:textSize="13sp"
                android:background="@android:color/transparent"
                android:paddingHorizontal="10dp"
                android:inputType="textPassword" />
            <Button
                android:id="@+id/btnSaveKey"
                android:layout_width="wrap_content"
                android:layout_height="38dp"
                android:text="SAVE"
                android:textColor="#FFFFFF"
                android:backgroundTint="#0284C7" />
        </LinearLayout>

        <FrameLayout
            android:id="@+id/cameraCard"
            android:layout_width="125dp"
            android:layout_height="165dp"
            android:layout_gravity="end"
            android:layout_marginTop="10dp"
            android:background="@drawable/card_bg"
            android:visibility="gone">
            <androidx.camera.view.PreviewView
                android:id="@+id/previewView"
                android:layout_width="match_parent"
                android:layout_height="match_parent" />
            <Button
                android:id="@+id/btnSwitchCam"
                android:layout_width="34dp"
                android:layout_height="34dp"
                android:layout_gravity="top|end"
                android:layout_margin="4dp"
                android:text="🔄"
                android:textSize="12sp"
                android:padding="0dp"
                android:backgroundTint="#800F172A" />
        </FrameLayout>

        <View
            android:layout_width="match_parent"
            android:layout_height="0dp"
            android:layout_weight="1" />

        <TextView
            android:id="@+id/tvSubtitle"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:text="Namaste."
            android:textColor="#F8FAFC"
            android:textSize="22sp"
            android:textStyle="bold"
            android:gravity="center"
            android:paddingHorizontal="14dp"
            android:layout_marginBottom="18dp"
            android:shadowColor="#000000"
            android:shadowDx="0"
            android:shadowDy="3"
            android:shadowRadius="10" />

        <Button
            android:id="@+id/btnToggleMaya"
            android:layout_width="wrap_content"
            android:layout_height="38dp"
            android:layout_gravity="center"
            android:text="WAKE MAYA"
            android:textColor="#93C5FD"
            android:textSize="11sp"
            android:letterSpacing="0.18"
            android:paddingHorizontal="22dp"
            android:backgroundTint="#1E293B"
            android:layout_marginBottom="10dp" />
    </LinearLayout>
</FrameLayout>
""")
print("PART 1 OK")
