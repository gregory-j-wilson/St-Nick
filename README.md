# St. Nick Radio

An old-fashioned Christmas Eve radio for people out making deliveries. It reads 18 true good news stories aloud, with classical Christmas music in between, for about 26 minutes, then starts again.

It is one long recording, so an Android phone can keep playing it with the screen off, and it is saved on the phone, so it works without signal.

## Run it

It is a static site with no build step. Serve this folder and open it:

    python3 -m http.server

To put it online, turn on GitHub Pages for the `main` branch, root folder.

## Make a new programme

1. Edit `tools/stories.py`: the stories, the host's links and where the music goes. Write each story in your own words and link to the report. Change `edition` in `tools/mix.py`, so saved positions start fresh.
2. `pip install kokoro-onnx soundfile mido` and `pip install --no-deps tinysoundfont`. You also need `ffmpeg`.
3. Download `kokoro-v1.0.onnx` and `voices-v1.0.bin` from the [kokoro-onnx releases](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0), and the [GeneralUser GS](https://github.com/mrbumpy409/GeneralUser-GS) soundfont.
4. From `tools/`:

       KOKORO_DIR=/path/to/models python record.py 0 1
       for n in noel midnight silent green adeste corelli1 corelli3 corelli6; do
         SOUNDFONT=/path/to/GeneralUser-GS.sf2 python music.py $n
       done
       python mix.py

## Credits

- Stories are retold from [Good News Network](https://www.goodnewsnetwork.org/) and [Sunny Skyz](https://www.sunnyskyz.com/). Each one in the app links to its report.
- Music scores are CC0 editions from the [Mutopia Project](https://www.mutopiaproject.org/): Corelli's Christmas Concerto (Op. 6 No. 8), The First Noel, It Came Upon the Midnight Clear, Silent Night, Greensleeves and Adeste Fideles.
- The voices are computer-generated with Kokoro. The instruments are from GeneralUser GS by S. Christian Collins.
