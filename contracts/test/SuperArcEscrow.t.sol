// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "forge-std/Test.sol";
import "../src/SuperArcEscrow.sol";

contract SuperArcEscrowTest is Test {
    MockUSDC usdc;
    SuperArcEscrow escrow;
    address sponsor = makeAddr("sponsor");
    address winner = makeAddr("winner");

    function setUp() public {
        usdc = new MockUSDC();
        escrow = new SuperArcEscrow(address(usdc));
        usdc.mint(sponsor, 1_000e6);
        vm.prank(sponsor);
        usdc.approve(address(escrow), type(uint256).max);
    }

    function test_fund_and_release() public {
        vm.prank(sponsor);
        escrow.fund(1, 500e6);
        assertEq(escrow.escrowed(1), 500e6);
        assertEq(usdc.balanceOf(address(escrow)), 500e6);

        escrow.release(1, winner, 500e6);
        assertEq(usdc.balanceOf(winner), 500e6);
        assertTrue(escrow.released(1));
    }

    function test_release_only_owner() public {
        vm.prank(sponsor);
        escrow.fund(2, 100e6);
        vm.prank(sponsor);
        vm.expectRevert(SuperArcEscrow.NotOwner.selector);
        escrow.release(2, winner, 100e6);
    }

    function test_cannot_release_twice() public {
        vm.prank(sponsor);
        escrow.fund(3, 100e6);
        escrow.release(3, winner, 100e6);
        vm.expectRevert(SuperArcEscrow.AlreadyReleased.selector);
        escrow.release(3, winner, 100e6);
    }

    function test_cannot_release_more_than_escrowed() public {
        vm.prank(sponsor);
        escrow.fund(4, 100e6);
        vm.expectRevert(SuperArcEscrow.InsufficientEscrow.selector);
        escrow.release(4, winner, 200e6);
    }

    function test_refund() public {
        vm.prank(sponsor);
        escrow.fund(5, 300e6);
        escrow.refund(5, sponsor);
        assertEq(usdc.balanceOf(sponsor), 1_000e6);
    }
}
