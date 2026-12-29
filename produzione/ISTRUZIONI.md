# Come si produce un episodio
1. Preparare i modelli (se mancano), in una cartella `M` fuori dal repository:
   - `python3 -m venv $M/v && $M/v/bin/pip install numpy soundfile sherpa-onnx`
   - voce: `https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/sherpa-onnx-supertonic-3-tts-int8-2026-05-11.tar.bz2` estratto in `$M/st` con `--strip-components=1`
   - controllo: `https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-small.tar.bz2` estratto in `$M/w`
   - servono anche ffmpeg, Node con Playwright/Chromium e il font Inter
2. Scrivere `episodi/epNN.json` prendendo `ep02.json` come modello (`tono` cambia la musica; `sfx: "vetro"` è facoltativo).
3. `M=... W=cartella_di_lavoro bash crea.sh NN`: crea `../video/epNN.mp4`. Le righe con punteggio sotto 0.90 vanno lette e, se la trascrizione è sbagliata, riscritte. Guardare sempre `W/epNN/fogli.png`.
4. Commit e push su `main`, poi programmare con il link raw che contiene l'hash del commit.
5. Copertina, sempre: `node copertina.js NN "Titolo" "Messaggio nel fumetto"` crea `../copertine/epNN.jpg`. Titolo breve, guardarla prima di usarla, poi passare il link raw in `videoThumbnailUrl` quando si programma il Reel (dopo l'uscita non si può più aggiungere da Metricool).
