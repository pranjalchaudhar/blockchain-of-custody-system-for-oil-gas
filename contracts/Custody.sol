// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract CustodyChain {
    struct Record {
        string sampleID;
        string location;
        string collector;
        string sampleType;
        string quantity;
        string quality;
        string hashValue;
        uint256 timestamp;
    }

    mapping(string => Record) public records;

    event RecordAdded(
        string sampleID,
        string location,
        string collector,
        string sampleType,
        string quantity,
        string quality,
        string hashValue,
        uint256 timestamp
    );

    function addRecord(
        string memory _sampleID,
        string memory _location,
        string memory _collector,
        string memory _sampleType,
        string memory _quantity,
        string memory _quality,
        string memory _hashValue
    ) public {
        Record memory newRecord = Record({
            sampleID: _sampleID,
            location: _location,
            collector: _collector,
            sampleType: _sampleType,
            quantity: _quantity,
            quality: _quality,
            hashValue: _hashValue,
            timestamp: block.timestamp
        });

        records[_sampleID] = newRecord;
        emit RecordAdded(
            _sampleID,
            _location,
            _collector,
            _sampleType,
            _quantity,
            _quality,
            _hashValue,
            block.timestamp
        );
    }

    function getRecord(string memory _sampleID)
        public
        view
        returns (
            string memory,
            string memory,
            string memory,
            string memory,
            string memory,
            string memory,
            string memory,
            uint256
        )
    {
        Record memory r = records[_sampleID];
        return (
            r.sampleID,
            r.location,
            r.collector,
            r.sampleType,
            r.quantity,
            r.quality,
            r.hashValue,
            r.timestamp
        );
    }

    function verifyRecord(string memory _sampleID, string memory _hashValue)
        public
        view
        returns (bool)
    {
        return
            keccak256(abi.encodePacked(records[_sampleID].hashValue)) ==
            keccak256(abi.encodePacked(_hashValue));
    }
}
