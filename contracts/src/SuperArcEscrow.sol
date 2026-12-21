// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/// @notice Minimal 6-decimals mock of USDC for the local Arc simulation chain.
contract MockUSDC {
    string public constant name = "USD Coin (Arc sim)";
    string public constant symbol = "USDC";
    uint8 public constant decimals = 6;

    mapping(address => uint256) public balanceOf;
    mapping(address => mapping(address => uint256)) public allowance;

    event Transfer(address indexed from, address indexed to, uint256 value);
    event Approval(address indexed owner, address indexed spender, uint256 value);

    function mint(address to, uint256 amount) external {
        balanceOf[to] += amount;
        emit Transfer(address(0), to, amount);
    }

    function approve(address spender, uint256 amount) external returns (bool) {
        allowance[msg.sender][spender] = amount;
        emit Approval(msg.sender, spender, amount);
        return true;
    }

    function transfer(address to, uint256 amount) external returns (bool) {
        require(balanceOf[msg.sender] >= amount, "insufficient balance");
        balanceOf[msg.sender] -= amount;
        balanceOf[to] += amount;
        emit Transfer(msg.sender, to, amount);
        return true;
    }

    function transferFrom(address from, address to, uint256 amount) external returns (bool) {
        require(balanceOf[from] >= amount, "insufficient balance");
        require(allowance[from][msg.sender] >= amount, "insufficient allowance");
        allowance[from][msg.sender] -= amount;
        balanceOf[from] -= amount;
        balanceOf[to] += amount;
        emit Transfer(from, to, amount);
        return true;
    }
}

/// @title SuperArcEscrow
/// @notice USDC bounty escrow for SuperArc. The service (SuperArc backend) funds
///         a listing escrow and releases payouts to winner wallets on Arc.
contract SuperArcEscrow {
    MockUSDC public immutable usdc;
    address public owner;
    mapping(uint256 => uint256) public escrowed; // listingId -> locked amount
    mapping(uint256 => bool) public released;

    event Funded(uint256 indexed listingId, address indexed sponsor, uint256 amount);
    event Released(uint256 indexed listingId, address indexed winner, uint256 amount);
    event Refunded(uint256 indexed listingId, address indexed sponsor, uint256 amount);

    error NotOwner();
    error NotFunded();
    error AlreadyReleased();
    error InsufficientEscrow();

    modifier onlyOwner() {
        if (msg.sender != owner) revert NotOwner();
        _;
    }

    constructor(address _usdc) {
        usdc = MockUSDC(_usdc);
        owner = msg.sender;
    }

    /// @notice Lock `amount` of USDC (6 decimals) in escrow for a listing.
    function fund(uint256 listingId, uint256 amount) external {
        usdc.transferFrom(msg.sender, address(this), amount);
        escrowed[listingId] += amount;
        emit Funded(listingId, msg.sender, amount);
    }

    /// @notice Release the payout for a listing to a winner wallet.
    function release(uint256 listingId, address winner, uint256 amount) external onlyOwner {
        if (released[listingId]) revert AlreadyReleased();
        if (escrowed[listingId] < amount) revert InsufficientEscrow();
        released[listingId] = true;
        escrowed[listingId] -= amount;
        usdc.transfer(winner, amount);
        emit Released(listingId, winner, amount);
    }

    /// @notice Refund remaining escrow to the sponsor if a listing is cancelled.
    function refund(uint256 listingId, address sponsor) external onlyOwner {
        if (escrowed[listingId] == 0) revert NotFunded();
        uint256 amount = escrowed[listingId];
        escrowed[listingId] = 0;
        usdc.transfer(sponsor, amount);
        emit Refunded(listingId, sponsor, amount);
    }
}
