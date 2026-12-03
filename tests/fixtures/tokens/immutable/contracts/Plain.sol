pragma solidity ^0.4.24;
contract Plain {
    mapping(address => uint256) balances;
    function transfer(address to, uint256 v) public returns (bool) { balances[to] += v; return true; }
}
