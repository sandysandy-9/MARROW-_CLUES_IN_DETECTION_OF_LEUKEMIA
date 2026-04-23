import tensorflow as tf
import os
import time
import matplotlib.pyplot as plt
import numpy as np
from utils.gan import make_generator_model, make_discriminator_model

# Constants
BUFFER_SIZE = 60000
BATCH_SIZE = 8 # Method to avoid OOM on smaller GPUs/CPUs
EPOCHS = 50
noise_dim = 100
num_examples_to_generate = 16
OUTPUT_DIR = 'static/augmented'

# Setup output directory
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

print(f"--> Initializing GAN Training...")

# 1. Load Data
# We will use the images in static/uploads as our "training set" for this demo
# In a real scenario, this would be a specific folder of "Early" or "Pro" cells
data_dir = os.path.join('static', 'uploads')
img_height, img_width = 224, 224

# Check if we have data
image_count = len([f for f in os.listdir(data_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg'))])
print(f"Found {image_count} images in {data_dir}")

if image_count == 0:
    print("WARNING: No images found. Creating dummy noise data for demonstration.")
    # Create dummy data if no images exist so the code runs
    train_images = np.random.rand(10, 224, 224, 3).astype('float32') * 255
    train_images = (train_images - 127.5) / 127.5 
    train_dataset = tf.data.Dataset.from_tensor_slices(train_images).shuffle(BUFFER_SIZE).batch(BATCH_SIZE)
else:
    # Safe Loading: Only load from static/uploads
    # We use list_files to avoid recursion into 'augmented' or 'output' folders
    list_ds = tf.data.Dataset.list_files(str(data_dir + '/*'), shuffle=False)
    
    def decode_img(img_path):
        img = tf.io.read_file(img_path)
        # Convert the compressed string to a 3D uint8 tensor
        img = tf.io.decode_image(img, channels=3, expand_animations=False)
        # Resize the image to the desired size
        img = tf.image.resize(img, [img_height, img_width])
        # Normalize to [-1, 1]
        img = (img - 127.5) / 127.5
        return img

    train_dataset = list_ds.map(decode_img, num_parallel_calls=tf.data.AUTOTUNE)
    train_dataset = train_dataset.shuffle(BUFFER_SIZE).batch(BATCH_SIZE)

# 2. Create Models
generator = make_generator_model()
discriminator = make_discriminator_model()

# 3. Define Loss and Optimizers
cross_entropy = tf.keras.losses.BinaryCrossentropy(from_logits=True)

def discriminator_loss(real_output, fake_output):
    real_loss = cross_entropy(tf.ones_like(real_output), real_output)
    fake_loss = cross_entropy(tf.zeros_like(fake_output), fake_output)
    return real_loss + fake_loss

def generator_loss(fake_output):
    return cross_entropy(tf.ones_like(fake_output), fake_output)

generator_optimizer = tf.keras.optimizers.Adam(1e-4)
discriminator_optimizer = tf.keras.optimizers.Adam(1e-4)

# 4. Training Step
seed = tf.random.normal([num_examples_to_generate, noise_dim])

@tf.function
def train_step(images):
    noise = tf.random.normal([BATCH_SIZE, noise_dim])

    with tf.GradientTape() as gen_tape, tf.GradientTape() as disc_tape:
      generated_images = generator(noise, training=True)

      real_output = discriminator(images, training=True)
      fake_output = discriminator(generated_images, training=True)

      gen_loss = generator_loss(fake_output)
      disc_loss = discriminator_loss(real_output, fake_output)

    gradients_of_generator = gen_tape.gradient(gen_loss, generator.trainable_variables)
    gradients_of_discriminator = disc_tape.gradient(disc_loss, discriminator.trainable_variables)

    generator_optimizer.apply_gradients(zip(gradients_of_generator, generator.trainable_variables))
    discriminator_optimizer.apply_gradients(zip(gradients_of_discriminator, discriminator.trainable_variables))

# 5. Training Loop
def train(dataset, epochs):
  print(f"Starting training for {epochs} epochs...")
  for epoch in range(epochs):
    start = time.time()

    for image_batch in dataset:
      train_step(image_batch)

    print ('Time for epoch {} is {} sec'.format(epoch + 1, time.time()-start))

    # Save the model every 15 epochs
    if (epoch + 1) % 15 == 0:
       generate_and_save_images(generator, epoch + 1, seed)

  # Generate after the final epoch
  generate_and_save_images(generator, epochs, seed)

def generate_and_save_images(model, epoch, test_input):
  # Notice `training` is set to False.
  # This is so all layers run in inference mode (batchnorm).
  predictions = model(test_input, training=False)

  fig = plt.figure(figsize=(4, 4))

  for i in range(predictions.shape[0]):
      plt.subplot(4, 4, i+1)
      # Rescale to [0, 255] for display
      img = (predictions[i, :, :, :] * 127.5 + 127.5).numpy().astype("uint8")
      plt.imshow(img)
      plt.axis('off')

  save_path = os.path.join(OUTPUT_DIR, 'image_at_epoch_{:04d}.png'.format(epoch))
  plt.savefig(save_path)
  print(f"Saved generated image to {save_path}")
  plt.close()

# Run
if __name__ == "__main__":
    train(train_dataset, EPOCHS)
