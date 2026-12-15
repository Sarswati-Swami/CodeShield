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

    pr_summary = db.Column(
        db.Text,
        nullable=True
    )

    source_code = db.Column(
        db.Text,
        nullable=True
    )

    findings = db.relationship(
        "InspectionFinding",
        backref="analysis_job",
        cascade="all, delete-orphan"
    )

    chat_messages = db.relationship(
        "ChatMessage",
        backref="analysis_job",
        cascade="all, delete-orphan",
        order_by="ChatMessage.id.asc()"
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
    remediation = db.relationship(
        "RemediationResult",
        back_populates="finding",
        uselist=False,
        cascade="all, delete-orphan"
    )

class RemediationResult(db.Model):

    __tablename__ = "remediation_results"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    finding_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "inspection_findings.id",
            ondelete="CASCADE"
        ),
        nullable=False,
        unique=True
    )

    finding_name = db.Column(
        db.String(255),
        nullable=False
    )

    root_cause = db.Column(
        db.Text,
        nullable=True
    )

    vulnerability_description = db.Column(
        db.Text,
        nullable=True
    )

    recommended_solution = db.Column(
        db.Text,
        nullable=True
    )

    corrected_code = db.Column(
        db.Text,
        nullable=True
    )

    correction_explanation = db.Column(
        db.Text,
        nullable=True
    )

    best_practices = db.Column(
        db.JSON,
        nullable=True
    )

    owasp_reference = db.Column(
        db.String(255),
        nullable=True
    )

    status = db.Column(
        db.String(30),
        default="completed",
        nullable=False
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    finding = db.relationship(
        "InspectionFinding",
        back_populates="remediation"
    )

class ChatMessage(db.Model):
    __tablename__ = "chat_messages"

    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(
        db.Integer,
        db.ForeignKey("analysis_jobs.id"),
        nullable=False
    )
    role = db.Column(db.String(20), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

