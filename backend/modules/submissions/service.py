"""Submissions service: review flow (pick winner -> escrow release)."""
from sqlalchemy.orm import Session

from modules.listings.models import Activity
from modules.escrow.service import release_escrow
from modules.submissions.models import Submission


def review_submission(db: Session, submission: Submission, accept: bool) -> Submission:
    listing = submission.listing

    if not accept:
        submission.status = "rejected"
        return submission

    # pick winner: rank by how many winners this listing already has
    current_winners = (
        db.query(Submission)
        .filter(Submission.listing_id == listing.id, Submission.status == "accepted")
        .count()
    )
    if current_winners >= listing.winner_count:
        raise ValueError("All winner slots for this listing are already taken")

    submission.status = "accepted"
    submission.placement = current_winners + 1

    # release escrow to the winner's wallet
    release_escrow(db, listing, [submission])

    db.add(Activity(
        kind="winner",
        message=(
            f"@{submission.user.username} won {submission.placement}"
            f"{'st' if submission.placement == 1 else 'nd' if submission.placement == 2 else 'rd' if submission.placement == 3 else 'th'} place "
            f"in '{listing.title[:50]}' ({listing.reward_usdc // max(1, listing.winner_count):,} USDC)"
        ),
        user_id=submission.user_id,
        listing_id=listing.id,
    ))

    if current_winners + 1 >= listing.winner_count:
        listing.status = "completed"
    return submission
