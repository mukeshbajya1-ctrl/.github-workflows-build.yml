<?xml version="1.0" encoding="utf-8"?>
<FrameLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="#050C16">

    <!-- Main Horizontal Sci-Fi HUD Layout (like screenshot) -->
    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="match_parent"
        android:orientation="horizontal"
        android:padding="12dp"
        android:weightSum="10">

        <!-- LEFT: Glowing Modules (MEMORY, SKILLS, CHARACTER, SETTING) -->
        <LinearLayout
            android:layout_width="0dp"
            android:layout_height="match_parent"
            android:layout_weight="3.3"
            android:gravity="center_vertical"
            android:orientation="vertical"
            android:paddingEnd="6dp">

            <Button
                android:id="@+id/btnKeyToggle"
                android:layout_width="match_parent"
                android:layout_height="44dp"
                android:layout_marginBottom="10dp"
                android:backgroundTint="#0D2B3E"
                android:text="MEMORY"
                android:textColor="#38BDF8"
                android:textSize="11sp"
                android:textStyle="bold" />

            <Button
                android:id="@+id/btnAccessibility"
                android:layout_width="match_parent"
                android:layout_height="44dp"
                android:layout_marginBottom="10dp"
                android:backgroundTint="#0B2E1E"
                android:text="SKILLS"
                android:textColor="#4ADE80"
                android:textSize="11sp"
                android:textStyle="bold" />

            <Button
                android:id="@+id/btnPersonaToggle"
                android:layout_width="match_parent"
                android:layout_height="44dp"
                android:layout_marginBottom="10dp"
                android:backgroundTint="#3B101E"
                android:text="CHARACTER"
                android:textColor="#FB7185"
                android:textSize="11sp"
                android:textStyle="bold" />

            <Button
                android:id="@+id/btnCamera"
                android:layout_width="match_parent"
                android:layout_height="44dp"
                android:backgroundTint="#1E293B"
                android:text="SETTING"
                android:textColor="#CBD5E1"
                android:textSize="11sp"
                android:textStyle="bold" />
        </LinearLayout>

        <!-- RIGHT: Maya Glowing Silhouette Card & Bottom Controls -->
        <RelativeLayout
            android:layout_width="0dp"
            android:layout_height="match_parent"
            android:layout_weight="6.7">

            <!-- Top Mode Pills (• new | • classic | voice) -->
            <LinearLayout
                android:id="@+id/topModeBar"
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:layout_alignParentTop="true"
                android:layout_centerHorizontal="true"
                android:layout_marginBottom="6dp"
                android:background="#0F172A"
                android:gravity="center_vertical"
                android:orientation="horizontal"
                android:paddingHorizontal="10dp"
                android:paddingVertical="4dp">

                <TextView
                    android:id="@+id/btnModeClassic"
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:paddingHorizontal="8dp"
                    android:text="• new"
                    android:textColor="#38BDF8"
                    android:textSize="11sp"
                    android:textStyle="bold" />

                <TextView
                    android:id="@+id/btnModeGalaxy"
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:paddingHorizontal="8dp"
                    android:text="• classic"
                    android:textColor="#64748B"
                    android:textSize="11sp" />

                <TextView
                    android:id="@+id/btnVoiceSwitch"
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:paddingStart="6dp"
                    android:text="🎙️ Aoede"
                    android:textColor="#94A3B8"
                    android:textSize="10sp" />
            </LinearLayout>

            <!-- Main Maya Glowing Canvas -->
            <com.maya.handsfree.MayaSpiralView
                android:id="@+id/mayaSpiral"
                android:layout_width="match_parent"
                android:layout_height="match_parent"
                android:layout_above="@+id/bottomBar"
                android:layout_below="@id/topModeBar" />

            <!-- Subtitle Overlay -->
            <TextView
                android:id="@+id/tvSubtitle"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:layout_above="@+id/bottomBar"
                android:layout_marginHorizontal="14dp"
                android:layout_marginBottom="10dp"
                android:gravity="center"
                android:text="सुन रही हूँ... बोलिए।"
                android:textColor="#E0F2FE"
                android:textSize="12sp" />

            <!-- Bottom Status Pill (• Partner is thinking | START/STOP) -->
            <LinearLayout
                android:id="@+id/bottomBar"
                android:layout_width="match_parent"
                android:layout_height="44dp"
                android:layout_alignParentBottom="true"
                android:layout_marginTop="6dp"
                android:background="#0B1320"
                android:gravity="center_vertical"
                android:orientation="horizontal"
                android:paddingHorizontal="12dp">

                <TextView
                    android:id="@+id/tvStatus"
                    android:layout_width="0dp"
                    android:layout_height="wrap_content"
                    android:layout_weight="1"
                    android:text="● maya is ready"
                    android:textColor="#38BDF8"
                    android:textSize="11sp"
                    android:textStyle="bold" />

                <Button
                    android:id="@+id/btnToggleMaya"
                    android:layout_width="wrap_content"
                    android:layout_height="34dp"
                    android:backgroundTint="#0F172A"
                    android:text="START AI"
                    android:textColor="#38BDF8"
                    android:textSize="10sp"
                    android:textStyle="bold" />
            </LinearLayout>
        </RelativeLayout>
    </LinearLayout>

    <!-- Hidden API Key Input Bar -->
    <LinearLayout
        android:id="@+id/keyBar"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_gravity="top"
        android:background="#0F172A"
        android:orientation="horizontal"
        android:padding="8dp"
        android:visibility="gone">

        <EditText
            android:id="@+id/etApiKey"
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:hint="Gemini API Key यहाँ डालें"
            android:textColor="#FFFFFF"
            android:textColorHint="#64748B"
            android:textSize="12sp" />

        <Button
            android:id="@+id/btnSaveKey"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:text="SAVE" />
    </LinearLayout>

    <!-- Hidden Persona Input Bar -->
    <LinearLayout
        android:id="@+id/personaBar"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_gravity="top"
        android:background="#0F172A"
        android:orientation="horizontal"
        android:padding="8dp"
        android:visibility="gone">

        <EditText
            android:id="@+id/etPersona"
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:textColor="#FFFFFF"
            android:textSize="12sp" />

        <Button
            android:id="@+id/btnSavePersona"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:text="OK" />
    </LinearLayout>

    <!-- Floating Camera Preview Card -->
    <FrameLayout
        android:id="@+id/cameraCard"
        android:layout_width="110dp"
        android:layout_height="150dp"
        android:layout_gravity="top|end"
        android:layout_margin="12dp"
        android:background="#000000"
        android:visibility="gone">

        <androidx.camera.view.PreviewView
            android:id="@+id/previewView"
            android:layout_width="match_parent"
            android:layout_height="match_parent" />

        <Button
            android:id="@+id/btnSwitchCam"
            android:layout_width="wrap_content"
            android:layout_height="30dp"
            android:layout_gravity="bottom|center_horizontal"
            android:backgroundTint="#80000000"
            android:text="FLIP"
            android:textColor="#FFFFFF"
            android:textSize="9sp" />
    </FrameLayout>

</FrameLayout>
