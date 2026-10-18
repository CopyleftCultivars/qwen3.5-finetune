# Natural Farming Chat

Flutter application using the local Cactus plugin in `packages/cactus`.

## Android flavors

The `production` flavor keeps the existing application ID and Qwen3 model.
The `qwen35` flavor installs side by side as
`com.copyleftcultivars.natural_farming_chat.qwen35` and uses the finetuned
Qwen3.5-2B bundle. The `minicpm47` flavor installs side by side as
`com.copyleftcultivars.natural_farming_chat.minicpm47` and uses the finetuned
MiniCPM-V 4.7 1B text bundle (Cactus CQ4, chainlink #12).

For local development, stage the converted bundle on the device and run that
flavor:

```sh
# Qwen3.5
adb push ../outputs/qwen35-combined-cactus-cq4/. /data/local/tmp/qwen35-combined-cq4/
flutter run --flavor qwen35 -d <device-id>

# MiniCPM-V 4.7 1B text
adb push ../minicpm-v4.7-finetune/outputs/b3/MiniCPM-V-4.7-1B-text-combined-cactus/. \
  /data/local/tmp/minicpm47-combined-cq4/
flutter run --flavor minicpm47 -d <device-id>
```

On first launch, ModelService copies the staged bundle into the app's private
model directory. The production flavor retains its existing Hugging Face
bundle download. Both experimental flavors also skip the second
embedding-model context and expose the full local tool list.

Build the production Android app with:

```sh
flutter build apk --release --flavor production
```

Build an Apple target with `flutter build ios --release` or
`flutter build macos --release`.
