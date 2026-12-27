from sqlalchemy import select
from app.databases.connection import SessionLocal
from app.models.core import User
from app.models.notes import (
    Note,
    NoteBlock,
    NoteFolder,
    NoteListItem,
    NoteTag,
    NoteTagMapping,
)


def seed_notes() -> None:
    db = SessionLocal()
    try:
        # Picks the first user in the DB (change email/username filter if needed)
        user = db.execute(select(User).order_by(User.id.asc())).scalars().first()
        if not user:
            print("No users found. Register a user first before seeding notes.")
            return

        # ------------------------------------------------------------------
        # 1. Tags
        # ------------------------------------------------------------------
        tag_defs = [
            ("Study", "#5CE0D2"),
            ("Personal", "#E6F463"),
            ("Ideas", "#C5B7F8"),
            ("Important", "#F8B7A9"),
        ]
        tags: dict[str, NoteTag] = {}
        for name, color in tag_defs:
            existing = (
                db.execute(
                    select(NoteTag).where(NoteTag.user_id == user.id, NoteTag.name == name)
                )
                .scalars()
                .first()
            )
            if not existing:
                existing = NoteTag(user_id=user.id, name=name, color=color)
                db.add(existing)
                db.flush()
            tags[name] = existing

        # ------------------------------------------------------------------
        # 2. Folders
        # ------------------------------------------------------------------
        folder_defs = [
            ("Physics Notes", "#FDE07B", 0),
            ("Chem Notes", "#FDE07B", 1),
            ("English Notes", "#FDE07B", 2),
            ("Practical", "#FDE07B", 3),
        ]
        folders: dict[str, NoteFolder] = {}
        for name, color, pos in folder_defs:
            existing = (
                db.execute(
                    select(NoteFolder).where(
                        NoteFolder.user_id == user.id,
                        NoteFolder.name == name,
                        NoteFolder.is_deleted.is_(False),
                    )
                )
                .scalars()
                .first()
            )
            if not existing:
                existing = NoteFolder(
                    user_id=user.id,
                    name=name,
                    color=color,
                    position=pos,
                )
                db.add(existing)
                db.flush()
            folders[name] = existing

        # ------------------------------------------------------------------
        # 3. Notes (skip if already seeded)
        # ------------------------------------------------------------------
        existing_notes_count = (
            db.execute(select(Note).where(Note.user_id == user.id)).scalars().first()
        )
        if existing_notes_count:
            print(f"Notes already exist for user '{user.id}'. Skipping note creation.")
            db.commit()
            return

        sample_notes = [
            {
                "title": "Home Decor Ideas",
                "color": "#FFFFFF",
                "is_pinned": True,
                "is_locked": False,
                "is_liked": True,
                "folder": None,
                "tags": ["Ideas", "Personal"],
                "blocks": [
                    (
                        "text",
                        "Minimalist floating shelves in warm matte white, paired with a small ceramic planter and warm indirect LED strip behind the desk.",
                        [],
                    )
                ],
            },
            {
                "title": "Phone Numbers",
                "color": "#F9C5D5",
                "is_pinned": True,
                "is_locked": False,
                "is_liked": False,
                "folder": None,
                "tags": ["Important"],
                "blocks": [
                    (
                        "text",
                        "Electrician: 98400-11223\nInternet Support: 1800-103-0121\nClinic: 044-2434-5678",
                        [],
                    )
                ],
            },
            {
                "title": "Design Thoughts",
                "color": "#FFF2B2",
                "is_pinned": False,
                "is_locked": False,
                "is_liked": True,
                "folder": None,
                "tags": ["Ideas"],
                "blocks": [
                    (
                        "text",
                        "Keep ExTaNo dark-first with crisp rounded cards, lime (#E6F463) primary accents, and bottom-pinned form actions so everything feels effortless on mobile.",
                        [],
                    )
                ],
            },
            {
                "title": "Documents",
                "color": "#FFF2B2",
                "is_pinned": False,
                "is_locked": True,
                "is_liked": False,
                "folder": None,
                "tags": ["Important", "Personal"],
                "blocks": [
                    (
                        "text",
                        "Passport renewal checklist and policy numbers stored offline.",
                        [],
                    )
                ],
            },
            {
                "title": "Lesson 1 - Kinematics",
                "color": "#FFFFFF",
                "is_pinned": False,
                "is_locked": False,
                "is_liked": False,
                "folder": "Physics Notes",
                "tags": ["Study"],
                "blocks": [
                    (
                        "text",
                        "Equations of motion under constant acceleration: v = u + at, s = ut + 0.5at^2, v^2 = u^2 + 2as.",
                        [],
                    ),
                    (
                        "checklist",
                        None,
                        [
                            ("Revise velocity-time graphs", True),
                            ("Solve 5 numerical problems", False),
                        ],
                    ),
                ],
            },
            {
                "title": "Lesson 2 - Laws of Motion",
                "color": "#FFFFFF",
                "is_pinned": False,
                "is_locked": False,
                "is_liked": False,
                "folder": "Physics Notes",
                "tags": ["Study"],
                "blocks": [
                    (
                        "text",
                        "Newton's three laws, free body diagrams, and friction on inclined planes.",
                        [],
                    )
                ],
            },
            {
                "title": "Lesson 3 - Work & Energy",
                "color": "#FFFFFF",
                "is_pinned": False,
                "is_locked": False,
                "is_liked": False,
                "folder": "Physics Notes",
                "tags": ["Study"],
                "blocks": [
                    (
                        "text",
                        "Work-energy theorem, conservative vs non-conservative forces, and power.",
                        [],
                    )
                ],
            },
        ]

        for idx, data in enumerate(sample_notes):
            note = Note(
                user_id=user.id,
                folder_id=folders[data["folder"]].id if data["folder"] else None,
                title=data["title"],
                note_type="text",
                color=data["color"],
                position=idx,
                is_pinned=data["is_pinned"],
                is_locked=data["is_locked"],
                is_liked=data["is_liked"],
            )
            db.add(note)
            db.flush()

            for b_idx, (b_type, b_content, items) in enumerate(data["blocks"]):
                block = NoteBlock(
                    user_id=user.id,
                    note_id=note.id,
                    block_type=b_type,
                    content=b_content,
                    position=b_idx,
                )
                db.add(block)
                db.flush()

                for i_idx, (item_text, done) in enumerate(items):
                    db.add(
                        NoteListItem(
                            user_id=user.id,
                            block_id=block.id,
                            content=item_text,
                            is_completed=done,
                            position=i_idx,
                        )
                    )

            for tag_name in data["tags"]:
                db.add(
                    NoteTagMapping(
                        user_id=user.id,
                        note_id=note.id,
                        tag_id=tags[tag_name].id,
                    )
                )

        db.commit()
        print(f"Seeded {len(tags)} tags, {len(folders)} folders, and {len(sample_notes)} notes for user ID {user.id}.")
    except Exception as exc:
        db.rollback()
        raise exc
    finally:
        db.close()


if __name__ == "__main__":
    seed_notes()