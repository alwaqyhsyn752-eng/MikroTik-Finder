package org.mtf.mikrotikfinder;

import android.app.Activity;
import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.content.Context;
import android.content.Intent;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.PowerManager;
import android.webkit.JavascriptInterface;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.net.URLEncoder;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public class MainActivity extends Activity {
    private WebView webView;
    private PowerManager.WakeLock wakeLock;
    private ExecutorService executor = Executors.newFixedThreadPool(20);

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        webView = new WebView(this);
        WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(true);
        
        webView.addJavascriptInterface(new WebAppInterface(this), "Android");
        webView.setWebViewClient(new WebViewClient());
        webView.loadUrl("file:///android_asset/index.html");
        setContentView(webView);

        PowerManager pm = (PowerManager) getSystemService(Context.POWER_SERVICE);
        wakeLock = pm.newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "MikroTik::WakeLock");
        wakeLock.acquire();

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            requestPermissions(new String[]{android.Manifest.permission.POST_NOTIFICATIONS}, 101);
        }
    }

    @Override
    protected void onDestroy() {
        if (wakeLock != null && wakeLock.isHeld()) wakeLock.release();
        super.onDestroy();
    }

    public class WebAppInterface {
        Context mContext;
        WebAppInterface(Context c) { mContext = c; }

        @JavascriptInterface
        public void sendRequest(final String urlStr, final String method, final String postData, final String reqId) {
            executor.execute(() -> {
                try {
                    URL url = new URL(urlStr);
                    HttpURLConnection conn = (HttpURLConnection) url.openConnection();
                    conn.setRequestMethod(method);
                    conn.setRequestProperty("User-Agent", "Mozilla/5.0 (Linux; Android 10)");
                    conn.setRequestProperty("Cookie", "username=" + postData);
                    conn.setConnectTimeout(5000);
                    conn.setReadTimeout(5000);

                    if (method.equals("POST")) {
                        conn.setDoOutput(true);
                        conn.setRequestProperty("Content-Type", "application/x-www-form-urlencoded");
                        OutputStream os = conn.getOutputStream();
                        os.write(("username=" + URLEncoder.encode(postData, "UTF-8") + "&password=&dst=" + URLEncoder.encode(urlStr.replace("/login", "/"), "UTF-8")).getBytes());
                        os.flush(); os.close();
                    }

                    BufferedReader in = new BufferedReader(new InputStreamReader(conn.getInputStream()));
                    StringBuilder response = new StringBuilder();
                    String line;
                    while ((line = in.readLine()) != null) response.append(line);
                    in.close();

                    // تأمين النص قبل إرساله للجافا سكريبت
                    final String result = response.toString()
                            .replace("\\", "\\\\")
                            .replace("'", "\\'")
                            .replace("\n", "\\n")
                            .replace("\r", "");

                    runOnUiThread(() -> webView.evaluateJavascript("window.onNativeResponse('" + reqId + "', '" + result + "');", null));
                } catch (Exception e) {
                    runOnUiThread(() -> webView.evaluateJavascript("window.onNativeResponse('" + reqId + "', 'ERROR');", null));
                }
            });
        }

        @JavascriptInterface
        public void showNotification(final String voucher) {
            NotificationManager nm = (NotificationManager) getSystemService(Context.NOTIFICATION_SERVICE);
            String channelId = "mikrotik_found";
            
            Notification.Builder builder;
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                nm.createNotificationChannel(new NotificationChannel(channelId, "Found", NotificationManager.IMPORTANCE_HIGH));
                builder = new Notification.Builder(mContext, channelId);
            } else {
                builder = new Notification.Builder(mContext);
            }
            
            builder.setSmallIcon(android.R.drawable.ic_dialog_info)
                   .setContentTitle("✅ تم إيجاد كرت صحيح!")
                   .setContentText("الكرت: " + voucher)
                   .setPriority(Notification.PRIORITY_HIGH)
                   .setAutoCancel(true);
            nm.notify(1, builder.build());
        }

        @JavascriptInterface
        public void openLogin(String url) {
            Intent i = new Intent(Intent.ACTION_VIEW, Uri.parse(url));
            startActivity(i);
        }
    }
}
