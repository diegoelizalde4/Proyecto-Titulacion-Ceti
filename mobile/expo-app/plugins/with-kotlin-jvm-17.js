// Config plugin: alinea la versión de JVM de Kotlin a 17 en el escáner ML Kit.
//
// @infinitered/react-native-mlkit-document-scanner sólo fija Java/Kotlin 17 cuando
// AGP < 8. Con AGP 8+, Java queda en 17 (valor de AGP) pero Kotlin toma la versión
// del JDK con que se compila (21 en el JBR de Android Studio) y Gradle rechaza la
// mezcla: "Inconsistent JVM-target compatibility ... (17) and ... (21)".
//
// Se inyecta en el build.gradle raíz para que sobreviva a `expo prebuild --clean`.
//
// Las tareas se buscan por nombre y el valor JVM_17 se saca del propio enum de la
// tarea: el módulo declara su kotlin-gradle-plugin en su buildscript, así que se
// carga con otro classloader y `withType(KotlinCompile)` desde la raíz no lo ve.
const { withProjectBuildGradle } = require("expo/config-plugins");

const MARK = "cardiodetect:kotlin-jvm-17-v2";

const GROOVY = `
// ${MARK}
subprojects { sub ->
  if (sub.name.startsWith("infinitered-")) {
    sub.tasks.matching { it.name ==~ /compile.*Kotlin/ }.configureEach { task ->
      def jvmTarget = task.compilerOptions.jvmTarget
      jvmTarget.set(Enum.valueOf(jvmTarget.get().getClass(), "JVM_17"))
    }
  }
}
`;

const KOTLIN = `
// ${MARK}
subprojects {
  if (name.startsWith("infinitered-")) {
    tasks.matching { Regex("compile.*Kotlin").matches(it.name) }.configureEach {
      val options = javaClass.getMethod("getCompilerOptions").invoke(this)
      @Suppress("UNCHECKED_CAST")
      val jvmTarget = options.javaClass.getMethod("getJvmTarget").invoke(options) as org.gradle.api.provider.Property<Any>
      val enumClass = jvmTarget.get().javaClass
      jvmTarget.set(enumClass.enumConstants.first { (it as Enum<*>).name == "JVM_17" })
    }
  }
}
`;

module.exports = function withKotlinJvm17(config) {
  return withProjectBuildGradle(config, (cfg) => {
    const gradle = cfg.modResults;
    if (!gradle.contents.includes(MARK)) {
      gradle.contents += gradle.language === "kt" ? KOTLIN : GROOVY;
    }
    return cfg;
  });
};
