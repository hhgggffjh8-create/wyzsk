package studio.knowledge

import android.content.Context
import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Column
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.text.input.PasswordVisualTransformation
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.net.URL
import javax.net.ssl.HttpsURLConnection
import java.io.File

@Composable
fun SyncPanel(context: Context, latest: () -> Uri?, close: () -> Unit) {
    var endpoint by remember { mutableStateOf("") }
    var token by remember { mutableStateOf("") }
    var key by remember { mutableStateOf("") }
    var rev by remember { mutableStateOf("0") }
    var note by remember { mutableStateOf("") }
    var busy by remember { mutableStateOf(false) }
    val scope = rememberCoroutineScope()
    val temp = remember { File.createTempFile("download-", ".kspkg", context.cacheDir) }
    DisposableEffect(Unit) { onDispose { temp.delete() } }
    val save = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("application/zip")) { target ->
        if (target != null) scope.launch {
            try {
                withContext(Dispatchers.IO) { context.contentResolver.openOutputStream(target,"wt")!!.use { out -> temp.inputStream().use { it.copyTo(out) } } }
                note = "已保存，可在知识馆中校验导入"
            } catch (e: Exception) { note = e.message.orEmpty() }
        }
    }
    fun transfer(upload: Boolean) {
        if (busy) return
        busy = true
        val name = key
        val base = endpoint.trimEnd('/')
        val secret = token
        val revision = rev
        scope.launch {
            try {
                val result = withContext(Dispatchers.IO) {
                    require(name.matches(Regex("[A-Za-z0-9_-]{1,100}")) && revision.toIntOrNull() != null) { "请填写有效 ID 和版本号" }
                    val url = URL(base)
                    require(url.protocol == "https" && url.userInfo == null && url.query == null && url.ref == null) { "服务地址须为 HTTPS" }
                    val conn = URL(base + "/v1/packages/" + name).openConnection() as HttpsURLConnection
                    try {
                        conn.instanceFollowRedirects = false
                        conn.connectTimeout = 10000
                        conn.readTimeout = 30000
                        conn.setRequestProperty("Authorization", "Bearer " + secret)
                        if (upload) {
                            val uri = requireNotNull(latest()) { "请先在知识馆选择本地文件" }
                            val length = context.contentResolver.openAssetFileDescriptor(uri,"r")!!.use { it.length }
                            require(length in 1..8388608L) { "需选择可读取长度且不超过 8 MiB 的文件" }
                            conn.requestMethod = "PUT"
                            conn.doOutput = true
                            conn.setFixedLengthStreamingMode(length)
                            conn.setRequestProperty("If-Match", "\""+revision+"\"")
                            conn.outputStream.use { out -> context.contentResolver.openInputStream(uri)!!.use { it.copyTo(out) } }
                        }
                        check(conn.responseCode in 200..299) { "HTTP ${conn.responseCode}" }
                        if (upload) JSONObject(conn.inputStream.bufferedReader().use { it.readText() }).getInt("revision").toString()
                        else {
                            require(conn.contentLengthLong in 1..8388608L) { "移动下载上限为 8 MiB" }
                            temp.outputStream().use { out -> conn.inputStream.use { it.copyTo(out) } }
                            conn.getHeaderField("ETag")?.trim('"') ?: revision
                        }
                    } finally { conn.disconnect() }
                }
                rev = result
                if (upload) note = "已上传版本 "+result else save.launch(name+".kspkg")
            } catch (e: Exception) { note = e.message.orEmpty() } finally { busy=false }
        }
    }
    AlertDialog(onDismissRequest=close, title={Text("跨设备同步")}, text={Column {
        OutlinedTextField(endpoint,{endpoint=it},label={Text("HTTPS 服务地址")})
        OutlinedTextField(token,{token=it},label={Text("访问令牌")},visualTransformation=PasswordVisualTransformation())
        OutlinedTextField(key,{key=it},label={Text("远端知识包 ID")})
        OutlinedTextField(rev,{rev=it},label={Text("基准版本，新建填 0")})
        TextButton(onClick={ transfer(false) }, enabled=!busy){Text("下载当前版本")}
        TextButton(onClick={ transfer(true) }, enabled=!busy){Text("上传最近选择的文件")}
        Text(note)
    }}, confirmButton={TextButton(onClick=close){Text("关闭")}})
}
