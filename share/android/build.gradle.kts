plugins {
    alias(libs.plugins.agp.lib)
}

android {
    namespace = "com.atlas.patch.share"

    buildFeatures {
        androidResources = false
        buildConfig = false
    }
}

dependencies {
    implementation(projects.services.daemonService)
}
