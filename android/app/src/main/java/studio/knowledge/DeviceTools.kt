package studio.knowledge

import android.app.ActivityManager
import android.content.Context
import android.hardware.Sensor
import android.hardware.SensorEvent
import android.hardware.SensorEventListener
import android.hardware.SensorManager
import android.os.Build
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Column
import androidx.compose.material3.*
import androidx.compose.runtime.*
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.io.ByteArrayOutputStream
import android.graphics.Bitmap
import android.webkit.MimeTypeMap

@Composable
fun DeviceTools(context: Context, latest: () -> android.net.Uri?, addMedia: (ByteArray, String, String) -> Unit, close: () -> Unit) {
    val sensors = remember { context.getSystemService(SensorManager::class.java) }
    var value by remember { mutableStateOf("传感器未启用") }
    var sampling by remember { mutableStateOf(false) }
    var note by remember { mutableStateOf("") }
    val scope = rememberCoroutineScope()
    DisposableEffect(sampling) {
        val listener = object : SensorEventListener {
            override fun onAccuracyChanged(sensor: Sensor?, accuracy: Int) {}
            override fun onSensorChanged(event: SensorEvent) {
                value = event.values.take(3).joinToString { "%.2f".format(it) } + " m/s²"
            }
        }
        if (sampling) {
            val sensor = sensors.getDefaultSensor(Sensor.TYPE_ACCELEROMETER)
            if (sensor == null || !sensors.registerListener(listener,sensor,SensorManager.SENSOR_DELAY_NORMAL)) value="加速度计不可用"
        }
        onDispose { sensors.unregisterListener(listener) }
    }
    val notificationPermission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        if (!granted) note = "通知权限已拒绝，可在设备面板查看任务结果"
    }
    val photo = rememberLauncherForActivityResult(ActivityResultContracts.TakePicturePreview()) { bitmap ->
        if (bitmap == null) note="拍摄已取消" else {
            val data=ByteArrayOutputStream()
            bitmap.compress(Bitmap.CompressFormat.JPEG,88,data)
            addMedia(data.toByteArray(),"image/jpeg","camera-preview.jpg")
            close()
        }
    }
    val album = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) scope.launch {
            try {
                val mime=context.contentResolver.getType(uri).orEmpty()
                require(mime.startsWith("image/") || mime.startsWith("audio/") || mime.startsWith("video/"))
                val bytes=withContext(Dispatchers.IO) {
                    context.contentResolver.openInputStream(uri)!!.use { input ->
                        val out=ByteArrayOutputStream()
                        val buf=ByteArray(65536)
                        while(true) {
                            val n=input.read(buf)
                            if(n<0) break
                            require(out.size()+n<=8388608) { "手机资源上限 8 MiB" }
                            out.write(buf,0,n)
                        }
                        out.toByteArray()
                    }
                }
                addMedia(bytes,mime,"media."+ (MimeTypeMap.getSingleton().getExtensionFromMimeType(mime) ?: "bin"))
                close()
            } catch(e:Exception) { note=e.message.orEmpty() }
        }
    }
    val memory = remember { ActivityManager.MemoryInfo().also { context.getSystemService(ActivityManager::class.java).getMemoryInfo(it) } }
    AlertDialog(onDismissRequest=close,title={Text("设备与实验")},text={Column {
        Text(Build.MODEL + " · Android " + Build.VERSION.RELEASE)
        Text("逻辑处理器 " + Runtime.getRuntime().availableProcessors() + " · 内存 " + memory.totalMem/1048576 + " MiB")
        Text("文件空间剩余 " + context.filesDir.usableSpace/1048576 + " MiB")
        Text(value)
        TextButton(onClick={sampling=!sampling}) { Text(if(sampling) "停止测量" else "测量加速度") }
        TextButton(onClick={runCatching { photo.launch(null) }.onFailure { note="相机不可用" }}) { Text("拍摄预览图") }
        TextButton(onClick={album.launch(arrayOf("image/*","audio/*","video/*"))}) { Text("从设备导入媒体") }
        TextButton(onClick={
            val uri=latest()
            if(uri==null) note="请先选择一个知识包" else {
                val extras=android.os.PersistableBundle().apply {putString("uri",uri.toString())}
                val work=android.app.job.JobInfo.Builder(1,android.content.ComponentName(context,VerifyDocumentJob::class.java)).setExtras(extras).setOverrideDeadline(1000).build()
                val result=context.getSystemService(android.app.job.JobScheduler::class.java).schedule(work)
                note=if(result==android.app.job.JobScheduler.RESULT_SUCCESS) "已提交后台文件校验" else "任务提交失败"
                if(Build.VERSION.SDK_INT>=33) notificationPermission.launch(android.Manifest.permission.POST_NOTIFICATIONS)
            }
        }) { Text("后台计算文件 SHA-256") }
        TextButton(onClick={note=context.getSharedPreferences("tasks",Context.MODE_PRIVATE).getString("lastDigest","尚无已完成任务").orEmpty()}) { Text("查看校验结果") }
        Text(note)
    }}, confirmButton={TextButton(onClick=close){Text("关闭")}})
}
