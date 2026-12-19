package com.haiderbyte.mula7azati;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.widget.RemoteViews;

public class TaskWidget extends AppWidgetProvider {
    static void push(Context ctx, AppWidgetManager m, int[] ids, String txt) {
        for (int id : ids) {
            RemoteViews v = new RemoteViews(ctx.getPackageName(), R.layout.widget_tasks);
            v.setTextViewText(R.id.wtext, txt);
            Intent o = new Intent(ctx, MainActivity.class);
            int flags = PendingIntent.FLAG_UPDATE_CURRENT;
            if (android.os.Build.VERSION.SDK_INT >= 23) flags |= PendingIntent.FLAG_IMMUTABLE;
            PendingIntent pi = PendingIntent.getActivity(ctx, 0, o, flags);
            v.setOnClickPendingIntent(R.id.wroot, pi);
            m.updateAppWidget(id, v);
        }
    }

    @Override
    public void onUpdate(Context ctx, AppWidgetManager m, int[] ids) {
        SharedPreferences sp = ctx.getSharedPreferences("mula7azati", 0);
        String txt = sp.getString("widget_text", "📝 افتح ملاحظاتي");
        push(ctx, m, ids, txt);
    }
}
