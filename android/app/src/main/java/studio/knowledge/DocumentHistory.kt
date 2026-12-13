package studio.knowledge

import android.content.Context
import android.database.sqlite.SQLiteDatabase
import android.database.sqlite.SQLiteOpenHelper
import android.net.Uri

class DocumentHistory(context: Context) : SQLiteOpenHelper(context, "documents.sqlite", null, 1) {
    override fun onCreate(db: SQLiteDatabase) {
        db.execSQL("CREATE TABLE recent(uri TEXT PRIMARY KEY, opened INTEGER NOT NULL)")
    }
    override fun onUpgrade(db: SQLiteDatabase, from: Int, to: Int) {}
    fun remember(uri: Uri) {
        writableDatabase.execSQL("INSERT OR REPLACE INTO recent VALUES(?,?)", arrayOf(uri.toString(), System.currentTimeMillis()))
    }
    fun latest(): Uri? = readableDatabase.rawQuery("SELECT uri FROM recent ORDER BY opened DESC LIMIT 1", null).use {
        if (it.moveToFirst()) Uri.parse(it.getString(0)) else null
    }
}
