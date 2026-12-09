=====================================================================
   V O I D . A S C I I     by moneygen | void.exe
   (video / photo  ->  ASCII art reel)
=====================================================================

BRAND BADALNA HO TO
  src/studio.py ke upar BRAND section mein ye 4 cheezein badal sakte ho:
     BRAND_NAME, BRAND_BY, WATERMARK (video ka tag), FILE_PREFIX
  Watermark nahi chahiye to WATERMARK = "" kar do, ya command mein --no-tag.


KYA HAI YE?
  Kisi bhi video ya photo ko ASCII characters ki art mein badalta hai.
  Output: 1080x1920 reel (ya wide / square), original audio ke saath.
  9 styles: mono, color, matrix, amber, cyber, ice, fire, paper, sketch.


FOLDER KA MATLAB
  VOID_ASCII/
  |-- run.bat            <- ISE DOUBLE-CLICK KARO (menu khulta hai)
  |-- setup.bat          <- sirf pehli baar (libraries install)
  |-- requirements.txt   <- libraries ki list
  |-- README.txt         <- ye guide
  |-- src/
  |     |-- studio.py    <- menu + download + batch (code)
  |     |-- engine.py    <- asli ASCII engine (code)
  |-- input/
  |     |-- videos/      <- apni VIDEOS yahan daalo
  |     |-- images/      <- apni PHOTOS yahan daalo
  |-- output/
        |-- videos/      <- ban gayi videos yahan milengi
        |-- images/      <- ban gayi PNG images yahan
        |-- previews/    <- preview frames yahan


PEHLI BAAR SETUP (sirf ek baar)
  1. Python 3.12 install karo (python.org). Install karte waqt
     "Add Python to PATH" ZAROOR tick karo.
  2. setup.bat double-click karo. Libraries apne aap install ho jayengi.
     (Agar pip blocked ho to PowerShell mein ye chalao:
        python -m pip install -r requirements.txt )


ROZ KA USE
  1. run.bat double-click karo.
  2. Menu se chuno:
       1  YouTube link paste karo -> download + ASCII, sab automatic
       2  input/videos ki video se ASCII
       3  input/images ki photo se ASCII (animated MP4 ya PNG)
       4  Sab files ek saath (batch)
       5  Saare styles ka preview (style chunne ke liye best)
       6  Output folder kholo
  3. Style, format, detail chuno (Enter dabane se default lag jata hai).
  4. Preview dekho -> theek lage to render hone do.
  5. Video output/videos mein milegi.


FORMATS
  reel    1080x1920   Instagram Reels / YouTube Shorts
  wide    1920x1080   YouTube / PC
  square  1080x1080   Instagram post


KISSE ACHHA AATA HAI
  + Bada chehra / aankhein, simple background, achhi roshni
  + Vertical (phone) video reel format ke liye
  - Bahut dark, bahut bheed wali, door se shoot ki hui video mein
    detail kam aati hai


DIRECT COMMAND (agar menu nahi chahiye)
  python src/studio.py input/videos/eyes.mp4 --style cyber --format reel --detail high
  python src/studio.py input/videos/eyes.mp4 --preview
  python src/studio.py input/images/me.jpg --style color --anim
  Options: --style  --format  --detail  --reveal 1.2  --scan
           --start 5 --dur 10 (sirf ek hissa)


TROUBLESHOOTING
  "Library missing"            -> setup.bat chalao
  "pip.exe blocked"            -> python -m pip install -r requirements.txt
  "Video open nahi hua"        -> codec issue. Convert karo:
        python -c "import imageio_ffmpeg,subprocess; subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-i','input/videos/X.mp4','-c:v','libx264','-pix_fmt','yuv420p','input/videos/X_fixed.mp4'])"
  YouTube download fail         -> python -m pip install -U yt-dlp
                                   Phir bhi na ho to video khud download/screen-record
                                   karke input/videos mein daalo.
  Instagram link nahi chalta    -> screen-record karke input/videos mein daalo.
  Render slow hai               -> normal (~10-15 fps). Pehle "sirf ek hissa" (10 sec)
                                   se test karo, ya Detail = Low rakho.
  Output bahut dark             -> Style "color"/"mono" mein try karo, ya
                                   engine.py mein gamma 0.85 -> 0.7 karo.


DHYAN RAKHO
  Kisi aur ki video edit karke post karni ho to creator ki permission lo
  ya credit do, warna copyright claim aa sakta hai.
