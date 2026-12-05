package com.eternalcraft.gripeverde.client.render;

/** Local form guidance only: never resolves a host or claims that it is reachable. */
public final class ServerFormFeedback {
    private ServerFormFeedback() {}

    public static String issue(String name, String raw, boolean needsName, boolean validAddress, boolean english) {
        if (needsName && (name == null || name.isBlank())) {
            return english ? "Enter a server name" : "Escribe un nombre";
        }
        String address = raw == null ? "" : raw.trim();
        if (address.isEmpty()) return english ? "Enter a server address" : "Escribe una dirección";
        if (validAddress) return "";
        if (address.contains("://")) {
            return english ? "Use host:port, not a URL" : "Usa host:puerto, no una URL";
        }
        for (int i = 0; i < address.length(); i++) {
            char c = address.charAt(i);
            if (Character.isWhitespace(c) || Character.isSpaceChar(c) || Character.isISOControl(c)) {
                return english ? "Remove spaces from the address" : "Quita espacios de la dirección";
            }
        }
        return english ? "Check the host and port" : "Revisa el host y el puerto";
    }
}
