"""Play Caramel-2 audio in real-time."""

import sys  # argv
import sounddevice as sd
from queue import Queue
import threading

SAMPLE_RATE = 48000
QSIZE = 3  # queue depth — keeps maximum ~900ms of audio buffered ahead of playback


def play_stream(text: str, voice: str = "caramel-2-female"):
    q: Queue = Queue(QSIZE)

    # Background thread: creates engine (MLX models) and pulls from generator
    def producer():
        from caramel import CaramelEngine
        engine = CaramelEngine()  # init in THIS thread so MLX binds here
        try:
            for chunk in engine.stream(text, voice):
                q.put(chunk)
        except Exception as e:
            q.put(e)
        q.put(None)  # sentinel (generation done)

    # Main thread: pulls from queue, feeds sounddevice
    def consumer():
        stream = sd.OutputStream(
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype='float32',
        )
        stream.start()
        while True:
            item = q.get()
            if item is None:
                break
            if isinstance(item, Exception):
                stream.stop()
                stream.close()
                return f"error: {item.__str__}"
            else:
                stream.write(item)
        stream.stop()
        stream.close()
        return f"you said: \"{text}\""

    threading.Thread(target=producer, daemon=True).start()
    return consumer()


if __name__ == "__main__":
    text = " ".join(sys.argv[1:])
    play_stream(text)
