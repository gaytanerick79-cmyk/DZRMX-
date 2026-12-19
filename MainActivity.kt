package com.dazrlabs.dzr

import android.annotation.SuppressLint
import android.os.Bundle
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.appcompat.app.AppCompatActivity
import com.chaquo.python.Python
import com.chaquo.python.android.AndroidPlatform
import java.io.File

class MainActivity : AppCompatActivity() {

    private lateinit var webView: WebView
    private var port: Int = 0

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        if (!Python.isStarted()) Python.start(AndroidPlatform(this))

        val filesDir = File(applicationContext.filesDir, "dzr").apply { mkdirs() }
        val py = Python.getInstance()
        val server = py.getModule("dazr_server")

        // Arranca Flask en un puerto efímero y devuelve el puerto
        port = server.callAttr("start_server", filesDir.absolutePath).toInt()

        webView = WebView(this).apply {
            settings.apply {
                javaScriptEnabled = true
                domStorageEnabled = true
                databaseEnabled = true
                allowFileAccess = false
                allowContentAccess = false
                mediaPlaybackRequiresUserGesture = false
                cacheMode = android.webkit.WebSettings.LOAD_DEFAULT
            }
            webViewClient = object : WebViewClient() {
                override fun shouldOverrideUrlLoading(v: WebView?, req: WebResourceRequest?): Boolean {
                    val host = req?.url?.host ?: return false
                    return host != "127.0.0.1" && host != "localhost"
                }
            }
            webChromeClient = WebChromeClient()
            loadUrl("http://127.0.0.1:$port/")
        }
        setContentView(webView)
    }

    override fun onDestroy() {
        try {
            Python.getInstance().getModule("dazr_server").callAttr("stop_server")
        } catch (_: Exception) { }
        super.onDestroy()
    }

    @Deprecated("Deprecated in Java")
    override fun onBackPressed() {
        if (::webView.isInitialized && webView.canGoBack()) webView.goBack()
        else super.onBackPressed()
    }
}