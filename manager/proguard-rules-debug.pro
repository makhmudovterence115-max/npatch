-dontobfuscate
-keep class com.beust.jcommander.** { *; }
-keep class com.atlas.patch.Patcher$Options { *; }
-keep class com.atlas.patch.share.LSPConfig { *; }
-keep class com.atlas.patch.share.PatchConfig { *; }
-keepclassmembers class org.lsposed.patch.NPatch {
    private <fields>;
}
-dontwarn com.google.auto.value.AutoValue$Builder
-dontwarn com.google.auto.value.AutoValue
