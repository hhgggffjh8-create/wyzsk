package studio.knowledge

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.job.JobParameters
import android.app.job.JobService
import android.net.Uri
import java.security.MessageDigest
import java.util.concurrent.Executors
import java.util.concurrent.Future

class VerifyDocumentJob : JobService() {
    private val executor = Executors.newSingleThreadExecutor()
    private var running: Future<*>? = null
    override fun onStartJob(params: JobParameters): Boolean {
        running = executor.submit {
            val result = runCatching {
                val digest = MessageDigest.getInstance("SHA-256")
                val uri = Uri.parse(params.extras.getString("uri"))
                contentResolver.openInputStream(uri)!!.use { stream ->
                    val buffer = ByteArray(65536)
                    while (!Thread.currentThread().isInterrupted) {
                        val n = stream.read(buffer)
                        if (n < 0) break
                        digest.update(buffer,0,n)
                    }
                }
                if (Thread.currentThread().isInterrupted) throw InterruptedException()
                digest.digest().joinToString("") { "%02x".format(it) }
            }.getOrElse { it.localizedMessage ?: "文件校验中断" }
            if (!Thread.currentThread().isInterrupted) {
                getSharedPreferences("tasks", MODE_PRIVATE).edit().putString("lastDigest", result).apply()
                val manager = getSystemService(NotificationManager::class.java)
                manager.createNotificationChannel(NotificationChannel("files","文件任务",NotificationManager.IMPORTANCE_LOW))
                if (manager.areNotificationsEnabled()) {
                    val notification = Notification.Builder(this, "files").setSmallIcon(android.R.drawable.stat_notify_more)
                        .setContentTitle("知识包 SHA-256").setContentText(result).setAutoCancel(true).build()
                    manager.notify(1, notification)
                }
                jobFinished(params,false)
            }
        }
        return true
    }
    override fun onStopJob(params: JobParameters): Boolean { running?.cancel(true); return true }
    override fun onDestroy() { executor.shutdownNow(); super.onDestroy() }
}
