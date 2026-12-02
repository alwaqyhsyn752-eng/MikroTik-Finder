package org.mtf.mikrotikfinder;

import android.app.Activity;
import android.os.Bundle;
import android.widget.TextView;
import com.chaquo.python.Python;
import com.chaquo.python.android.AndroidPlatform;

public class MainActivity extends Activity {
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        
        TextView textView = new TextView(this);
        textView.setText("MikroTik Finder is Loading Python...");
        textView.setTextSize(20);
        setContentView(textView);

        if (!Python.isStarted()) {
            Python.start(new AndroidPlatform(this));
        }
        
        textView.setText("✅ Python & Chaquopy Loaded Successfully!\n\nReady to build the UI.");
    }
}
