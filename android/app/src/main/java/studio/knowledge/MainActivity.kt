package studio.knowledge

import android.net.Uri
import android.content.Intent
import android.os.Bundle
import android.util.Base64
import android.webkit.*
import android.content.pm.ActivityInfo
import androidx.activity.ComponentActivity
import androidx.lifecycle.lifecycleScope
import kotlinx.coroutines.launch
import androidx.activity.compose.setContent
import androidx.activity.compose.BackHandler
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.viewinterop.AndroidView
import androidx.webkit.WebViewAssetLoader
import org.json.JSONObject
import org.json.JSONTokener
import java.io.ByteArrayInputStream

class MainActivity : ComponentActivity() {
    private val home = "https://appassets.androidplatform.net/assets/index.html"
    private lateinit var web: WebView
    private val history by lazy { DocumentHistory(this) }
    private var message by mutableStateOf("")
    private val exportFile by lazy { java.io.File(cacheDir, "current.kspkg") }
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val loader = WebViewAssetLoader.Builder().addPathHandler("/assets/", WebViewAssetLoader.AssetsPathHandler(this)).build()
        web = WebView(this).apply {
            settings.javaScriptEnabled = true
            settings.domStorageEnabled = true
            settings.blockNetworkLoads = true
            settings.allowFileAccess = false
            settings.allowContentAccess = false
            webViewClient = object : WebViewClient() {
                override fun shouldOverrideUrlLoading(v: WebView, r: WebResourceRequest) = r.isForMainFrame && r.url.toString() != home
                override fun shouldInterceptRequest(v: WebView, r: WebResourceRequest): WebResourceResponse? =
                    loader.shouldInterceptRequest(r.url) ?: WebResourceResponse("text/plain", "UTF-8", 403, "Denied", emptyMap(), ByteArrayInputStream(byteArrayOf()))
            }
            webChromeClient = WebChromeClient()
            loadUrl(home)
        }
        setContent {
            var devices by remember { mutableStateOf(false) }
            if (devices) DeviceTools(this, { history.latest() }, { bytes, mime, name ->
                if (web.url == home) {
                    val data = JSONObject.quote(Base64.encodeToString(bytes, Base64.NO_WRAP))
                    val file = JSONObject.quote(name)
                    val type = JSONObject.quote(mime)
                    web.evaluateJavascript("""ks111Import([new File([Uint8Array.from(atob($data),c=>c.charCodeAt(0))],$file,{type:$type})]).then(()=>toast('媒体导入完成')).catch(e=>toast(e.message));void 0""", null)
                }
            }, {devices=false})
            var syncing by remember { mutableStateOf(false) }
            if (syncing) SyncPanel(this, { history.latest() }, { syncing = false })
            var immersive by remember { mutableStateOf(false) }
            DisposableEffect(immersive) {
                val bars = androidx.core.view.WindowCompat.getInsetsController(window, window.decorView)
                if (immersive) bars.hide(androidx.core.view.WindowInsetsCompat.Type.systemBars())
                else bars.show(androidx.core.view.WindowInsetsCompat.Type.systemBars())
                onDispose { bars.show(androidx.core.view.WindowInsetsCompat.Type.systemBars()) }
            }
            var busy by remember { mutableStateOf(false) }
            val save = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("application/zip")) { uri ->
                if (uri != null) runCatching {
                    contentResolver.openOutputStream(uri, "wt")!!.use { out -> exportFile.inputStream().use { it.copyTo(out) } }
                }.onSuccess { message = "已导出知识包" }.onFailure { message = it.message.orEmpty() }
                exportFile.delete()
                busy = false
            }
            val review: (Uri?) -> Unit = { uri ->
                if (uri != null && web.url == home) runCatching {
                    val raw = contentResolver.openInputStream(uri)!!.use { stream ->
                        val buf = java.io.ByteArrayOutputStream()
                        val chunk = ByteArray(65536)
                        while (true) {
                            val n = stream.read(chunk)
                            if (n < 0) break
                            require(buf.size() + n <= 8 * 1024 * 1024) { "移动导入上限为 8 MiB" }
                            buf.write(chunk, 0, n)
                        }
                        buf.toByteArray()
                    }
                    runCatching { contentResolver.takePersistableUriPermission(uri, Intent.FLAG_GRANT_READ_URI_PERMISSION); history.remember(uri) }
                    val data = JSONObject.quote(Base64.encodeToString(raw, Base64.NO_WRAP))
                    web.evaluateJavascript("""(()=>{u89Open();const f=document.querySelector('input[accept*=".kspkg"]');const d=new DataTransfer();d.items.add(new File([Uint8Array.from(atob($data),c=>c.charCodeAt(0))],'mobile.kspkg'));f.files=d.files;f.dispatchEvent(new Event('change'))})()""", null)
                }.onFailure { message = it.message.orEmpty() }
            }
            val open = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument(), onResult = review)
            BackHandler {
                if (immersive) immersive = false else if (web.canGoBack()) web.goBack() else {
                    web.evaluateJavascript("""(()=>{const overlay=document.querySelector('#overlay .modalcover,.u42popover');if(overlay){document.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',bubbles:true}));return true}const back=document.querySelector('.u77back');if(back){back.click();return true}if(typeof screen==='string'&&screen==='editor'){wk13Home('learn');return true}return false})()""") { handled ->
                        if (handled != "true") finish()
                    }
                }
            }
            MaterialTheme { Column(Modifier.fillMaxSize().safeDrawingPadding()) {
                if (!immersive) {
                    Row {
                        TextButton(onClick = { web.evaluateJavascript("wk13Home('learn')", null) }) { Text("知识馆") }
                        TextButton(onClick = { open.launch(arrayOf("*/*")) }) { Text("导入") }
                        TextButton(enabled = !busy, onClick = {
                            if (web.url == home) {
                                busy = true
                                lifecycleScope.launch {
                                    try {
                                        val start = """window.__ksTransfer=null;(async()=>{try{const p=state.packages.find(x=>x.id===pid)||state.packages[0];const {blob}=await u89Encode(p,state.resources);if(blob.size>8388608)throw Error('移动导出上限为 8 MiB');const r=new FileReader();r.onload=()=>window.__ksTransfer={data:r.result.split(',')[1]};r.onerror=()=>window.__ksTransfer={error:'读取失败'};r.readAsDataURL(blob)}catch(e){window.__ksTransfer={error:e.message}}})();void 0"""
                                        evalJs(start)
                                        val data = kotlinx.coroutines.withTimeout(30000) {
                                            var value = "null"
                                            while (value == "null") {
                                                kotlinx.coroutines.delay(100)
                                                value = evalJs("window.__ksTransfer")
                                            }
                                            JSONObject(value)
                                        }
                                        require(!data.has("error")) { data.optString("error") }
                                        exportFile.writeBytes(Base64.decode(data.getString("data"), Base64.DEFAULT))
                                        save.launch("Knowledge-Studio.kspkg")
                                    } catch (e: Exception) { message = e.message.orEmpty(); busy = false }
                                    finally { web.evaluateJavascript("delete window.__ksTransfer", null) }
                                }
                            }
                        }) { Text("导出") }
                        TextButton(onClick = { immersive = true }) { Text("阅读") }
                    }
                    Row {
                        TextButton(onClick = { devices = true }) { Text("设备") }
                        TextButton(onClick = { syncing = true }) { Text("同步") }
                        TextButton(onClick = { history.latest()?.let(review) ?: run { message = "暂无最近文件" } }) { Text("最近文件") }
                        TextButton(onClick = {
                            val uri = history.latest()
                            if (uri == null) message = "请先选择文件" else {
                                val intent = Intent(Intent.ACTION_SEND).setType("application/zip").putExtra(Intent.EXTRA_STREAM, uri).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
                                startActivity(Intent.createChooser(intent, "分享知识包"))
                            }
                        }) { Text("分享文件") }
                        TextButton(onClick = {
                            requestedOrientation = if (resources.configuration.orientation == android.content.res.Configuration.ORIENTATION_PORTRAIT) ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE else ActivityInfo.SCREEN_ORIENTATION_SENSOR_PORTRAIT
                        }) { Text("旋转") }
                    }
                    if (message.isNotEmpty()) Text(message)
                }
                AndroidView(factory = { web }, modifier = Modifier.fillMaxSize())
            } }
        }
    }
    private suspend fun evalJs(code: String): String = kotlin.coroutines.suspendCoroutine { cont ->
        web.evaluateJavascript(code) { cont.resumeWith(Result.success(it ?: "null")) }
    }
    override fun onPause() { web.onPause(); super.onPause() }
    override fun onResume() { super.onResume(); web.onResume() }
    override fun onDestroy() { web.stopLoading(); web.destroy(); history.close(); super.onDestroy() }
}
