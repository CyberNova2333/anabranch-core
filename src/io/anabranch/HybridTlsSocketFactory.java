// SPDX-License-Identifier: Apache-2.0
// This file is part of Anabranch Core and is licensed under Apache-2.0 (see LICENSE and NOTICE).
package io.anabranch;

import java.io.IOException;
import java.lang.reflect.Method;
import java.net.InetAddress;
import java.net.Socket;
import java.util.Arrays;
import javax.net.ssl.SSLParameters;
import javax.net.ssl.SSLSocket;
import javax.net.ssl.SSLSocketFactory;

/** Preserves the connection's trust configuration and narrows each TLS socket locally. */
final class HybridTlsSocketFactory extends SSLSocketFactory {
    private static final String GROUP = "X25519MLKEM768";
    private static final String TLS = "TLSv1.3";
    private static final String REQUIREMENT =
            "HTTPS requires a JSSE provider supporting TLS 1.3 and the X25519MLKEM768 named group";

    final SSLSocketFactory delegate;
    private final Method getGroups;
    private final Method setGroups;

    HybridTlsSocketFactory(SSLSocketFactory delegate) throws IOException {
        this.delegate = delegate;
        try {
            // Older Java/Android runtimes must still be able to load the core and use HTTP.
            getGroups = SSLParameters.class.getMethod("getNamedGroups");
            setGroups = SSLParameters.class.getMethod("setNamedGroups", String[].class);
        } catch (ReflectiveOperationException | SecurityException e) {
            throw new IOException(REQUIREMENT, e);
        }
    }

    private Socket configure(Socket socket) throws IOException {
        boolean ready = false;
        try {
            if (!(socket instanceof SSLSocket)) throw new IOException(REQUIREMENT);
            SSLSocket tls = (SSLSocket) socket;
            SSLParameters parameters = tls.getSSLParameters();
            String[] groups = (String[]) getGroups.invoke(parameters);
            // A null list means provider defaults. An explicit list can reflect administrator policy.
            if (groups != null && !Arrays.asList(groups).contains(GROUP)) throw new IOException(REQUIREMENT);
            String[] selected = {GROUP};
            parameters.setProtocols(new String[] {TLS});
            setGroups.invoke(parameters, (Object) selected);
            tls.setSSLParameters(parameters);
            if (!Arrays.equals(selected, (String[]) getGroups.invoke(tls.getSSLParameters()))
                    || !Arrays.equals(new String[] {TLS}, tls.getEnabledProtocols())) {
                throw new IOException(REQUIREMENT);
            }
            ready = true;
            return tls;
        } catch (ReflectiveOperationException | IllegalArgumentException e) {
            throw new IOException(REQUIREMENT, e);
        } finally {
            if (!ready) socket.close();
        }
    }

    @Override public String[] getDefaultCipherSuites() { return delegate.getDefaultCipherSuites(); }
    @Override public String[] getSupportedCipherSuites() { return delegate.getSupportedCipherSuites(); }
    @Override public Socket createSocket() throws IOException { return configure(delegate.createSocket()); }
    @Override public Socket createSocket(Socket socket, String host, int port, boolean close) throws IOException {
        return configure(delegate.createSocket(socket, host, port, close));
    }
    @Override public Socket createSocket(String host, int port) throws IOException {
        return configure(delegate.createSocket(host, port));
    }
    @Override public Socket createSocket(String host, int port, InetAddress local, int localPort) throws IOException {
        return configure(delegate.createSocket(host, port, local, localPort));
    }
    @Override public Socket createSocket(InetAddress address, int port) throws IOException {
        return configure(delegate.createSocket(address, port));
    }
    @Override public Socket createSocket(InetAddress address, int port, InetAddress local, int localPort) throws IOException {
        return configure(delegate.createSocket(address, port, local, localPort));
    }
}
