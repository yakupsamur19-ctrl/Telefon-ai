#!/data/data/com.termux/files/usr/bin/bash
# Telefon AI'yi baslatir: once model, sonra uygulamanin konustugu sunucu.
termux-wake-lock
cd "$(dirname "$0")"
if ! pgrep -x llama-server >/dev/null; then
  nohup llama-server -m ~/model.gguf --port 8080 -c 4096 > ~/llm.log 2>&1 &
  echo "Model aciliyor, 20 saniye icinde hazir olur..."
fi
python web.py
