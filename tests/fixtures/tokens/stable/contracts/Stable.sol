// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;
import {SignatureChecker} from "./SignatureChecker.sol";
// function permit is mentioned in a comment and must not count twice
contract Stable is Initializable {
    address public masterMinter;
    modifier onlyOwner() { _; }
    function pause() external onlyOwner {}
    function blacklist(address a) external onlyOwner {}
    function permit(address o, address s, uint256 v, uint256 d, bytes memory sig) external whenNotPaused {
        require(SignatureChecker.isValidSignatureNow(o, bytes32(0), sig));
    }
    function transferWithAuthorization(address f, address t, uint256 v, bytes memory sig) external {}
    function upgradeTo(address impl) external onlyOwner {}
}
