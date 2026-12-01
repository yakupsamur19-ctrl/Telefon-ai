package com.telefonai.app

import android.app.Activity
import android.app.AlertDialog
import android.content.Intent
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.os.Bundle
import android.speech.RecognizerIntent
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import android.widget.Toast
import org.json.JSONArray
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL

class MainActivity : Activity() {

    private val sunucu = "http://127.0.0.1:8000"
    private val sesKodu = 101

    private lateinit var liste: LinearLayout
    private lateinit var kaydirma: ScrollView
    private lateinit var kutu: EditText
    private var mesgul = false

    private fun dp(x: Int): Int = (x * resources.displayMetrics.density).toInt()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        val kok = LinearLayout(this)
        kok.orientation = LinearLayout.VERTICAL
        kok.setBackgroundColor(Color.parseColor("#F3F4F6"))
        kok.fitsSystemWindows = true

        // Ust cubuk
        val ust = LinearLayout(this)
        ust.orientation = LinearLayout.HORIZONTAL
        ust.gravity = Gravity.CENTER_VERTICAL
        ust.setPadding(dp(16), dp(8), dp(8), dp(8))
        val baslik = TextView(this)
        baslik.text = "Telefon AI"
        baslik.textSize = 20f
        baslik.setTypeface(null, Typeface.BOLD)
        baslik.setTextColor(Color.parseColor("#111111"))
        ust.addView(baslik, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f))
        val yeni = Button(this)
        yeni.text = "Yeni"
        yeni.setOnClickListener { yeniSohbet() }
        ust.addView(yeni)
        kok.addView(ust)

        // Mesaj listesi
        kaydirma = ScrollView(this)
        liste = LinearLayout(this)
        liste.orientation = LinearLayout.VERTICAL
        liste.setPadding(dp(8), dp(8), dp(8), dp(8))
        kaydirma.addView(liste)
        kok.addView(kaydirma, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f))

        // Alt cubuk: mikrofon, yazi kutusu, gonder
        val alt = LinearLayout(this)
        alt.orientation = LinearLayout.HORIZONTAL
        alt.gravity = Gravity.CENTER_VERTICAL
        alt.setPadding(dp(8), dp(6), dp(8), dp(6))

        val mikrofon = Button(this)
        mikrofon.text = "🎤"
        mikrofon.textSize = 20f
        mikrofon.setOnClickListener { dinle() }
        alt.addView(mikrofon)

        kutu = EditText(this)
        kutu.hint = "Yaz veya konuş..."
        kutu.maxLines = 4
        kutu.setPadding(dp(14), dp(10), dp(14), dp(10))
        val kutuArka = GradientDrawable()
        kutuArka.cornerRadius = dp(20).toFloat()
        kutuArka.setColor(Color.WHITE)
        kutu.background = kutuArka
        alt.addView(kutu, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f))

        val gonder = Button(this)
        gonder.text = "Gönder"
        gonder.setOnClickListener { yolla(kutu.text.toString()) }
        alt.addView(gonder)

        kok.addView(alt)
        setContentView(kok)

        balon("Merhaba! Ne yapmamı istersin?", false)
        if (kayitliKod().isEmpty()) kodIste()
    }

    private fun kayitliKod(): String =
        getSharedPreferences("ayar", MODE_PRIVATE).getString("kod", "") ?: ""

    private fun kodIste() {
        val giris = EditText(this)
        giris.hint = "Termux'ta yazan kod"
        AlertDialog.Builder(this)
            .setTitle("Bağlantı kodu")
            .setMessage("Termux'ta baslat.sh çalışınca ekranda yazan kodu gir.")
            .setView(giris)
            .setCancelable(false)
            .setPositiveButton("Kaydet") { _, _ ->
                getSharedPreferences("ayar", MODE_PRIVATE).edit()
                    .putString("kod", giris.text.toString().trim()).apply()
            }
            .show()
    }

    private fun balon(metin: String, kullanici: Boolean): TextView {
        val t = TextView(this)
        t.text = metin
        t.textSize = 16f
        t.setPadding(dp(14), dp(10), dp(14), dp(10))
        val arka = GradientDrawable()
        arka.cornerRadius = dp(16).toFloat()
        arka.setColor(if (kullanici) Color.parseColor("#2563EB") else Color.WHITE)
        t.background = arka
        t.setTextColor(if (kullanici) Color.WHITE else Color.parseColor("#111111"))
        t.maxWidth = (resources.displayMetrics.widthPixels * 0.82).toInt()
        val lp = LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT
        )
        lp.setMargins(dp(4), dp(4), dp(4), dp(4))
        lp.gravity = if (kullanici) Gravity.END else Gravity.START
        t.layoutParams = lp
        liste.addView(t)
        asagiKaydir()
        return t
    }

    private fun asagiKaydir() {
        kaydirma.post { kaydirma.fullScroll(View.FOCUS_DOWN) }
    }

    private fun yolla(metin: String) {
        if (metin.isBlank() || mesgul) return
        mesgul = true
        balon(metin.trim(), true)
        val bekle = balon("Düşünüyor...", false)
        kutu.setText("")

        Thread {
            var cevap = ""
            var adimlar = ""
            var bekleyen: JSONArray? = null
            var yanlisKod = false
            try {
                val r = istek("/sor", JSONObject().put("mesaj", metin.trim()))
                cevap = r.optString("cevap", "(cevap yok)")
                val a = r.optJSONArray("adimlar")
                if (a != null && a.length() > 0) {
                    adimlar = (0 until a.length()).joinToString("\n") { "• " + a.getString(it) }
                }
                bekleyen = r.optJSONArray("bekleyen")
            } catch (e: IllegalAccessException) {
                cevap = "Bağlantı kodu yanlış."
                yanlisKod = true
            } catch (e: Exception) {
                cevap = "Sunucuya ulaşılamadı. Termux'ta baslat.sh çalışıyor mu?"
            }
            runOnUiThread {
                bekle.text = if (adimlar.isEmpty()) cevap else cevap + "\n\n" + adimlar
                mesgul = false
                asagiKaydir()
                if (yanlisKod) kodIste()
                if (bekleyen != null && bekleyen.length() > 0) onayIste(bekleyen, 0)
            }
        }.start()
    }

    private fun istek(yol: String, govde: JSONObject): JSONObject {
        val c = URL(sunucu + yol).openConnection() as HttpURLConnection
        c.requestMethod = "POST"
        c.connectTimeout = 5000
        c.readTimeout = 600000
        c.doOutput = true
        c.setRequestProperty("Content-Type", "application/json; charset=utf-8")
        c.setRequestProperty("X-Anahtar", kayitliKod())
        c.outputStream.use { it.write(govde.toString().toByteArray(Charsets.UTF_8)) }
        if (c.responseCode == 403) throw IllegalAccessException("kod")
        val metin = c.inputStream.bufferedReader(Charsets.UTF_8).use { it.readText() }
        return JSONObject(metin)
    }

    private fun yeniSohbet() {
        liste.removeAllViews()
        balon("Yeni sohbet. Ne yapmamı istersin?", false)
        Thread {
            try {
                istek("/yeni", JSONObject())
            } catch (e: Exception) {
            }
        }.start()
    }

    private fun onayIste(a: JSONArray, i: Int) {
        if (i >= a.length()) return
        val o = a.getJSONObject(i)
        val dosya = o.getString("dosya")
        val kod = o.optString("kod", "")
        AlertDialog.Builder(this)
            .setTitle("Yeni yetenek: $dosya")
            .setMessage(if (kod.length > 1500) kod.substring(0, 1500) + "\n..." else kod)
            .setCancelable(false)
            .setPositiveButton("Onayla") { _, _ ->
                karar("/onayla", dosya)
                onayIste(a, i + 1)
            }
            .setNegativeButton("Reddet") { _, _ ->
                karar("/reddet", dosya)
                onayIste(a, i + 1)
            }
            .show()
    }

    private fun karar(yol: String, dosya: String) {
        Thread {
            try {
                istek(yol, JSONObject().put("dosya", dosya))
            } catch (e: Exception) {
            }
        }.start()
    }

    private fun dinle() {
        val i = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
        i.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
        i.putExtra(RecognizerIntent.EXTRA_LANGUAGE, "tr-TR")
        i.putExtra(RecognizerIntent.EXTRA_PROMPT, "Söyle...")
        try {
            startActivityForResult(i, sesKodu)
        } catch (e: Exception) {
            Toast.makeText(this, "Ses tanıma bulunamadı", Toast.LENGTH_LONG).show()
        }
    }

    @Deprecated("Basit tutmak icin eski yontem")
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        if (requestCode == sesKodu && resultCode == RESULT_OK) {
            val s = data?.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS)?.firstOrNull()
            if (!s.isNullOrBlank()) yolla(s)
        }
    }
}
