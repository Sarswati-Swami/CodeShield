
from datetime import datetime, timezone

from database import db


class CodeSubmission(db.Model):

    __tablename__ = "code_submissions"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    file_name = db.Column(
        db.String(255),
        nullable=False
    )

    language = db.Column(
        db.String(50),
        nullable=False
    )

    file_path = db.Column(
        db.String(500),
        nullable=True
    )


class AnalysisJob(db.Model):

    __tablename__ = "analysis_jobs"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    file_name = db.Column(
        db.String(255),
        nullable=False
    )

    language = db.Column(
        db.String(50),
        nullable=False
    )

    analysis_timestamp = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    status = db.Column(
        db.String(30),
        default="completed"
    )

    findings = db.relationship(
        "InspectionFinding",
        backref="analysis_job",
        cascade="all, delete-orphan"
    )


class InspectionFinding(db.Model):

    __tablename__ = "inspection_findings"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    job_id = db.Column(
        db.Integer,
        db.ForeignKey("analysis_jobs.id"),
        nullable=False
    )

    agent_name = db.Column(
        db.String(100),
        nullable=False
    )

    issue_type = db.Column(
        db.String(255),
        nullable=False
    )

    severity = db.Column(
        db.String(30),
        nullable=False
    )

    file_name = db.Column(
        db.String(255),
        nullable=False
    )

    line_number = db.Column(
        db.Integer,
        nullable=True
    )

    description = db.Column(
        db.Text,
        nullable=True
    )

    recommendation = db.Column(
        db.Text,
        nullable=True
    )

    owasp_category = db.Column(
        db.String(255),
        nullable=True
    )

    analysis_timestamp = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
