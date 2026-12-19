# Criptografía y Post-Cuántico (PQC) — NCL

## Inventario Criptográfico

### Algoritmos en Uso

| Uso | Algoritmo | Propósito | Estado PQC |
|-----|-----------|-----------|------------|
| Hashing (integridad, IDs) | SHA-256 | Checksums, cache keys, request IDs | ⚠️ Vulnerable a Grover (2^128) |
| Hashing (passwords - no aplica) | — | NCL no almacena passwords | N/A |
| Firmas (releases - futuro) | Ed25519 / ECDSA P-256 | Verificación de artifacts | ❌ Roto por Shor |
| TLS (GitHub Actions, PyPI) | X25519 + AES-GCM | Transporte seguro | ❌ Roto por Shor |
| Git commits | SHA-1 (Git interno) | Identificación de objetos | ⚠️ Debilitado |

### Dependencias Criptográficas

| Dependencia | Uso | Algoritmos |
|-------------|-----|------------|
| `cryptography` (via PyPI, pip-audit) | Posible uso futuro | Varios |
| `hashlib` (stdlib) | SHA-256, SHA-512 | SHA-2 |
| `secrets` (stdlib) | Tokens aleatorios | CSPRNG del OS |
| `uuid` (stdlib) | Request IDs | Aleatorio v4 |

## Evaluación PQC

### Riesgo Actual
- **Corto plazo (0-5 años)**: Bajo — NCL no usa criptografía de clave pública en runtime
- **Medio plazo (5-15 años)**: Medio — SHA-256 debilitado por Grover; firmas de releases vulnerables
- **Largo plazo (15+ años)**: Alto — Todo ECC/RSA roto

### Migración Planificada

| Componente | Algoritmo Actual | Candidato PQC | Timeline |
|------------|------------------|---------------|----------|
| Hashing (SHA-256) | SHA-256 | SHA-384 / SHA-512 / SHAKE256 | Cuando NIST estandarice |
| Firmas releases | Ed25519 | ML-DSA (Dilithium) / SLH-DSA (SPHINCS+) | Post-estandarización NIST |
| TLS | X25519 | Kyber / FrodoKEM | Via GitHub/PyPI |

## Acciones Inmediatas

1. **SHA-256 → SHA-512** para nuevos hashes internos (mitigación simple 2x)
2. **Monitorear** estandarización NIST PQC (FIPS 203/204/205)
3. **Preparar** migración de firmas de releases a ML-DSA
4. **Documentar** en SBOM los algoritmos criptográficos de dependencias

## Referencias

- NIST PQC: https://csrc.nist.gov/projects/post-quantum-cryptography
- ETSI GR QKD 005: Quantum-Safe Cryptography
- SPDX SBOM: incluye campo `cryptoAlgorithms` (futuro)

---

*Versión 1.0 — 19-12-2026*