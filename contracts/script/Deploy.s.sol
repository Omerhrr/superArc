// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "forge-std/Script.sol";
import "../src/SuperArcEscrow.sol";

contract Deploy is Script {
    function run() external {
        uint256 serviceKey = vm.envUint("SERVICE_KEY");
        vm.startBroadcast(serviceKey);

        MockUSDC usdc = new MockUSDC();
        SuperArcEscrow escrow = new SuperArcEscrow(address(usdc));

        // Mint operating float to the service wallet and pre-approve the escrow
        usdc.mint(vm.addr(serviceKey), 100_000_000e6); // 100,000,000 USDC
        usdc.approve(address(escrow), type(uint256).max);

        vm.stopBroadcast();

        console2.log("MOCK_USDC", address(usdc));
        console2.log("ESCROW", address(escrow));
        console2.log("SERVICE", vm.addr(serviceKey));
    }
}
