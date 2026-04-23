import tensorflow as tf
import os

data_dir = os.path.join('static', 'uploads')
if not os.path.exists(data_dir):
    print(f"Directory not found: {data_dir}")
    exit()

files = [f for f in os.listdir(data_dir) if os.path.isfile(os.path.join(data_dir, f))]

print(f"Checking {len(files)} files in {data_dir}...")

for filename in files:
    path = os.path.join(data_dir, filename)
    try:
        
        raw = tf.io.read_file(path)
        
        image = tf.io.decode_image(raw, channels=3, expand_animations=False)
        
        _ = image.numpy()
        print(f"[OK] {filename}")
    except Exception as e:
        print(f"[ERROR] {filename}: {e}")
