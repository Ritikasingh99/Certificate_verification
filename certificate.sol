// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract CertificateVerification {

    mapping(string => bool) public certificates;
    string[] public allCertificates;

    function issueCertificate(string memory _hash) public {
        require(certificates[_hash] == false, "Already Issued");

        certificates[_hash] = true;
        allCertificates.push(_hash);
    }

    function verifyCertificate(string memory _hash) public view returns (bool) {
        return certificates[_hash];
    }

    function getAllCertificates() public view returns (string[] memory) {
        return allCertificates;
    }
}
