
private fun decodeComponent(value: String): String = java.net.URLDecoder.decode(value.replace("+", "%2B"), "UTF-8")

// Tsunagu provides GraalJS instead of the Android QuickJS runtime.
private fun playerContext(): org.graalvm.polyglot.Context = org.graalvm.polyglot.Context.newBuilder("js")
    .allowAllAccess(false)
    .resourceLimits(org.graalvm.polyglot.ResourceLimits.newBuilder().statementLimit(100000, null).build())
    .build()

private fun org.graalvm.polyglot.Context.evaluatePlayer(input: String, expression: String): String {
    getBindings("js").putMember("t", input)
    return eval("js", expression).asString()
}
