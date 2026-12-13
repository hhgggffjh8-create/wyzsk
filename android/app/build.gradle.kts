plugins {
    id("com.android.application") version "8.7.3"
    id("org.jetbrains.kotlin.android") version "2.0.21"
    id("org.jetbrains.kotlin.plugin.compose") version "2.0.21"
}
android {
    namespace = "studio.knowledge"
    compileSdk = 35
    defaultConfig {
        applicationId = "studio.knowledge"
        minSdk = 26
        targetSdk = 35
        versionCode = 1
        versionName = "1.0-VS36"
    }
    buildFeatures { compose = true }
    compileOptions { sourceCompatibility = JavaVersion.VERSION_17; targetCompatibility = JavaVersion.VERSION_17 }
    kotlinOptions { jvmTarget = "17" }
}
dependencies {
    implementation("androidx.activity:activity-compose:1.10.1")
    implementation("androidx.compose.material3:material3:1.3.2")
    implementation("androidx.webkit:webkit:1.12.1")
}

dependencyLocking { lockAllConfigurations() }
