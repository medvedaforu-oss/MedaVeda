import java.io.InputStream;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.HashSet;
import java.util.HexFormat;
import java.util.jar.JarFile;

class VerifyAabJarSignatures {
    public static void main(String[] args) throws Exception {
        String expected = "8c9598e4ea0722bcd6f2690b1060b001d9fff619f7c18b4b3bb5b092a4cbf300";
        int verified = 0;
        int total = 0;
        var names = new HashSet<String>();
        try (var jar = new JarFile(Path.of(args[0]).toFile(), true)) {
            var entries = jar.entries();
            byte[] buffer = new byte[65536];
            while (entries.hasMoreElements()) {
                var entry = entries.nextElement();
                if (!names.add(entry.getName())) throw new SecurityException("Duplicate ZIP entry");
                if (entry.isDirectory() || entry.getName().startsWith("META-INF/")) continue;
                total++;
                try (InputStream input = jar.getInputStream(entry)) {
                    while (input.read(buffer) != -1) { }
                }
                var signers = entry.getCodeSigners();
                if (signers == null || signers.length != 1) throw new SecurityException("Unsigned or multiple-signer payload: " + entry.getName());
                var certificate = signers[0].getSignerCertPath().getCertificates().get(0);
                String actual = HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(certificate.getEncoded()));
                if (!expected.equals(actual)) throw new SecurityException("Unexpected payload signer");
                verified++;
            }
        }
        if (total == 0 || total != verified) throw new SecurityException("Incomplete payload verification");
        System.out.println("{\"status\":\"PASS\",\"verified_payload_entries\":" + verified + ",\"unsigned_payload_entries\":0,\"duplicate_entries\":0,\"certificate_sha256\":\"" + expected + "\"}");
    }
}
