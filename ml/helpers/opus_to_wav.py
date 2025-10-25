import os
from pydub import AudioSegment

input_folder = "../ml_data/motorcycle_engine"
output_folder = "../ml_data/motorcycle_engine"

os.makedirs(output_folder, exist_ok=True)

for file_name in os.listdir(input_folder):
    if file_name.lower().endswith(".opus"):
        input_path = os.path.join(input_folder, file_name)
        output_name = os.path.splitext(file_name)[0] + ".wav"
        output_path = os.path.join(output_folder, output_name)

        try:
            # Let FFmpeg detect container automatically
            audio = AudioSegment.from_file(input_path)
            audio.export(output_path, format="wav")
            print(f"✅ Converted: {file_name} → {output_name}")
        except Exception as e:
            print(f"❌ Failed to convert {file_name}: {e}")

print("\n🎉 All possible OPUS files have been processed!")
