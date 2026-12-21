package com.haiderbyte.mula7azati;

import android.app.AlarmManager;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.webkit.JavascriptInterface;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import androidx.appcompat.app.AppCompatActivity;
import androidx.biometric.BiometricManager;
import androidx.biometric.BiometricPrompt;
import androidx.core.app.ActivityCompat;
import androidx.core.content.ContextCompat;

public class MainActivity extends AppCompatActivity {
    private WebView web;
    private static final String PREFS = "mula7azati";
    private static final String CH = "tasks";

    @Override
    protected void onCreate(Bundle savedInstance) {
        super.onCreate(savedInstance);

        NotificationManager nm = (NotificationManager) getSystemService(Context.NOTIFICATION_SERVICE);
        if (Build.VERSION.SDK_INT >= 26 && nm != null) {
            NotificationChannel c = new NotificationChannel(CH, "تذكير المهام", NotificationManager.IMPORTANCE_HIGH);
            c.setDescription("تنبيهات مهام ملاحظاتي");
            nm.createNotificationChannel(c);
        }
        if (Build.VERSION.SDK_INT >= 33) {
            if (ContextCompat.checkSelfPermission(this, "android.permission.POST_NOTIFICATIONS") != PackageManager.PERMISSION_GRANTED) {
                ActivityCompat.requestPermissions(this, new String[]{"android.permission.POST_NOTIFICATIONS"}, 7);
            }
        }

        web = new WebView(this);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(true);
        s.setAllowContentAccess(true);
        s.setAllowFileAccessFromFileURLs(true);
        s.setAllowUniversalAccessFromFileURLs(true);

        web.setWebViewClient(new WebViewClient());
        web.setWebChromeClient(new WebChromeClient());
        web.setBackgroundColor(0xFFF6F3EC);
        web.addJavascriptInterface(new Bridge(), "PallyLock");
        web.addJavascriptInterface(new BioBridge(), "AndroidBio");

        setContentView(web);
        if (savedInstance == null) {
            web.loadUrl("file:///android_asset/index.html");
        } else {
            web.restoreState(savedInstance);
        }
    }

    @Override
    protected void onSaveInstanceState(Bundle outState) {
        super.onSaveInstanceState(outState);
        if (web != null) web.saveState(outState);
    }

    @Override
    public void onBackPressed() {
        if (web != null && web.canGoBack()) {
            web.goBack();
        } else {
            super.onBackPressed();
        }
    }

    private void js(final String code) {
        if (web != null) {
            web.post(new Runnable() {
                @Override public void run() { web.evaluateJavascript(code, null); }
            });
        }
    }

    private boolean biometricAvailable() {
        int r = BiometricManager.from(MainActivity.this)
                .canAuthenticate(BiometricManager.Authenticators.BIOMETRIC_WEAK);
        return r == BiometricManager.BIOMETRIC_SUCCESS;
    }

    private void startBiometricPrompt() {
        runOnUiThread(new Runnable() {
            @Override public void run() {
                if (!biometricAvailable()) {
                    js("window.__bio&&window.__bio(false)");
                    return;
                }
                BiometricPrompt bp = new BiometricPrompt(MainActivity.this,
                        ContextCompat.getMainExecutor(MainActivity.this),
                        new BiometricPrompt.AuthenticationCallback() {
                            @Override
                            public void onAuthenticationSucceeded(BiometricPrompt.AuthenticationResult result) {
                                js("window.__bio&&window.__bio(true)");
                            }

                            @Override
                            public void onAuthenticationError(int errorCode, CharSequence errString) {
                                js("window.__bio&&window.__bio(false)");
                            }
                        });
                BiometricPrompt.PromptInfo info = new BiometricPrompt.PromptInfo.Builder()
                        .setTitle("فتح ملاحظاتي")
                        .setSubtitle("افتح ببصمة")
                        .setNegativeButtonText("استخدام الرقم السري")
                        .build();
                bp.authenticate(info);
            }
        });
    }

    private class BioBridge {
        @JavascriptInterface
        public boolean isAvailable() {
            return biometricAvailable();
        }

        @JavascriptInterface
        public boolean available() {
            return biometricAvailable();
        }

        @JavascriptInterface
        public void authenticate() {
            startBiometricPrompt();
        }
    }

    private class Bridge {
        @JavascriptInterface
        public boolean bioAvailable() {
            return biometricAvailable();
        }

        @JavascriptInterface
        public void authenticate() {
            startBiometricPrompt();
        }

        @JavascriptInterface
        public void share(final String text) {
            runOnUiThread(new Runnable() {
                @Override public void run() {
                    Intent i = new Intent(Intent.ACTION_SEND);
                    i.setType("text/plain");
                    i.putExtra(Intent.EXTRA_TEXT, text);
                    startActivity(Intent.createChooser(i, "مشاركة الملاحظة"));
                }
            });
        }

        @JavascriptInterface
        public void remind(final String id, final String title, final long ms) {
            try {
                AlarmManager am = (AlarmManager) getSystemService(Context.ALARM_SERVICE);
                if (am == null) return;
                Intent i = new Intent(MainActivity.this, ReminderReceiver.class);
                i.setData(Uri.parse("mula7azati://task/" + id));
                i.putExtra("title", title);
                int req = id.hashCode();
                int flags = PendingIntent.FLAG_UPDATE_CURRENT;
                if (Build.VERSION.SDK_INT >= 23) flags |= PendingIntent.FLAG_IMMUTABLE;
                PendingIntent pi = PendingIntent.getBroadcast(MainActivity.this, req, i, flags);
                try {
                    if (Build.VERSION.SDK_INT >= 31 && am.canScheduleExactAlarms()) {
                        am.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, ms, pi);
                    } else if (Build.VERSION.SDK_INT >= 23) {
                        am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, ms, pi);
                    } else {
                        am.set(AlarmManager.RTC_WAKEUP, ms, pi);
                    }
                } catch (Exception e) {
                    am.set(AlarmManager.RTC_WAKEUP, ms, pi);
                }
            } catch (Exception e) {
            }
        }

        @JavascriptInterface
        public void cancel(final String id) {
            try {
                AlarmManager am = (AlarmManager) getSystemService(Context.ALARM_SERVICE);
                if (am == null) return;
                Intent i = new Intent(MainActivity.this, ReminderReceiver.class);
                i.setData(Uri.parse("mula7azati://task/" + id));
                int flags = PendingIntent.FLAG_NO_CREATE;
                if (Build.VERSION.SDK_INT >= 23) flags |= PendingIntent.FLAG_IMMUTABLE;
                PendingIntent pi = PendingIntent.getBroadcast(MainActivity.this, id.hashCode(), i, flags);
                if (pi != null) {
                    am.cancel(pi);
                    pi.cancel();
                }
            } catch (Exception e) {
            }
        }

        @JavascriptInterface
        public void widget(final String text) {
            try {
                SharedPreferences sp = getSharedPreferences(PREFS, 0);
                sp.edit().putString("widget_text", text).apply();
                AppWidgetManager m = AppWidgetManager.getInstance(MainActivity.this);
                int[] ids = m.getAppWidgetIds(new ComponentName(MainActivity.this, TaskWidget.class));
                if (ids != null && ids.length > 0) {
                    TaskWidget.push(MainActivity.this, m, ids, text);
                }
            } catch (Exception e) {
            }
        }
    }
}
