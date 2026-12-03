// Toy consensus code for tests.
#include <pubkey.h>
bool CheckSig(const CPubKey& pubkey, const uint256& h, const std::vector<unsigned char>& sig) {
    // CPubKey::Verify is the ECDSA path
    return pubkey.Verify(h, sig) && VerifySchnorr(h, sig);
}
bool CheckECDSASignature(int x) { return x > 0; }
