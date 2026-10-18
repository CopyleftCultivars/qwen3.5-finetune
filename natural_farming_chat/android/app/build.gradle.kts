plugins {
    id("com.android.application")
    id("kotlin-android")
    // The Flutter Gradle Plugin must be applied after the Android and Kotlin Gradle plugins.
    id("dev.flutter.flutter-gradle-plugin")
}

android {
    namespace = "com.copyleftcultivars.natural_farming_chat"
    compileSdk = flutter.compileSdkVersion
    ndkVersion = flutter.ndkVersion

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    kotlinOptions {
        jvmTarget = JavaVersion.VERSION_17.toString()
    }

    defaultConfig {
        // TODO: Specify your own unique Application ID (https://developer.android.com/studio/build/application-id.html).
        applicationId = "com.copyleftcultivars.natural_farming_chat"
        // You can update the following values to match your application needs.
        // For more information, see: https://flutter.dev/to/review-gradle-config.
        minSdk = 24
        targetSdk = flutter.targetSdkVersion
        versionCode = flutter.versionCode
        versionName = flutter.versionName
    }

    flavorDimensions += "model"
    productFlavors {
        create("production") {
            dimension = "model"
            manifestPlaceholders["appLabel"] = "Natural Farming Chat"
        }
        create("qwen35") {
            dimension = "model"
            applicationIdSuffix = ".qwen35"
            versionNameSuffix = "-qwen35"
            manifestPlaceholders["appLabel"] = "Natural Farming Chat (Qwen3.5)"
        }
        create("minicpm47") {
            dimension = "model"
            applicationIdSuffix = ".minicpm47"
            versionNameSuffix = "-minicpm47"
            manifestPlaceholders["appLabel"] = "Natural Farming Chat (MiniCPM 4.7)"
        }
    }

    buildTypes {
        release {
            // TODO: Add your own signing config for the release build.
            // Signing with the debug keys for now, so `flutter run --release` works.
            signingConfig = signingConfigs.getByName("debug")
        }
    }
}

flutter {
    source = "../.."
}
