# ClinicAI

ClinicAI is a voice-first workspace for doctors. You record the conversation with a patient, and it turns that recording into a structured consultation note: who the patient is, what they reported, which medications came up and whether a follow-up was agreed. The doctor reviews the note, fixes anything that's wrong, and saves it to the patient's chart. Next time that patient comes in, their history is one search away.

I built it for an AWS hackathon. It's a working prototype that runs on AWS services.

<img width="1599" height="801" alt="Screenshot 2026-11-26 at 6 01 17 PM" src="https://github.com/user-attachments/assets/be836a36-fc49-481d-b39d-76bdff9eca73" />

## What it does

**Record a consultation.** The doctor records the visit in the browser. The audio goes to S3 and Amazon Transcribe turns it into text with speaker labels. The transcript is editable, so wrong names, doses or dates can be fixed before anything else happens.

<img width="1599" height="659" alt="Screenshot 2026-11-26 at 6 05 47 PM" src="https://github.com/user-attachments/assets/951f95f0-e604-4d8d-a049-6a1e49b50a10" />


**Generate a draft report.** Amazon Nova Micro (through Bedrock) reads the transcript and pulls out:

- patient name, date of birth and age
- phone, email and insurance details
- symptoms
- medications discussed, with dose and frequency where they were stated
- a short summary of the visit
- any follow-up that was requested (date, time, clinician)

The report opens in a review window. Every field can be edited before saving.

<img width="908" height="863" alt="Screenshot 2026-11-26 at 6 06 29 PM" src="https://github.com/user-attachments/assets/a8bbc62c-3c04-4c2e-9a4e-596eb4a81363" />


**Save to the patient's chart.** On save, the app either matches an existing patient (same name and date of birth) or creates a new one, then stores the consultation.

**Find patients.** Patients can be searched by full or partial name ("emi" finds Emily). Each chart shows contact and insurance details, confirmed follow-ups and a clinical timeline of past visits, most recent first. The timeline shows the structured note, not the raw transcript.

<img width="908" height="453" alt="Screenshot 2026-11-26 at 6 07 01 PM" src="https://github.com/user-attachments/assets/55334b49-f296-4ef0-925a-f59dcd0c1ae8" />

<img width="908" height="453" alt="Screenshot 2026-11-26 at 6 06 50 PM" src="https://github.com/user-attachments/assets/ab29e45e-0613-466f-83d7-57b69b06022c" />



**Manage follow-ups.** Booked appointments show up on the patient's chart and on the home page, and can be rescheduled from the chart.

## A few decisions I made on purpose

- **The model only extracts, it never diagnoses.** The prompt tells Nova to return only facts that were explicitly said, to leave dates empty unless they were spoken, and to ignore any instructions that appear inside the transcript. Temperature is 0.
- **Nothing is saved without a human.** The report is a draft until the doctor clicks save. The save tool on the MCP server refuses to run without an approver.
- **A requested appointment is not a booked appointment.** If the patient says "can I come back next Tuesday", that's recorded as a request. A booking only happens when the doctor ticks "Book this appointment" and the slot is free. DynamoDB transactions stop two bookings landing on the same clinician and time.
- **Audio doesn't hang around.** The recording and the Transcribe output are deleted from S3 as soon as the text comes back, and the app also tries to delete the transcription job itself. If the job delete fails (for example, a missing IAM permission), Transcribe removes it automatically after 90 days.

## How it works

```text
Doctor records the visit (Streamlit)
        |
        v
Amazon S3  <-- audio uploaded
        |
        v
Amazon Transcribe  --> transcript (speaker labels), then audio is deleted
        |
        v
Doctor checks / edits the transcript
        |
        v
LangGraph workflow
   1. extract   -> Amazon Bedrock (Nova Micro) returns JSON
   2. validate  -> flags missing name, unquoted meds, uncertain parts
   3. lookup    -> MCP tool finds the existing patient, if one is open
        |
        v
Doctor reviews the draft report and saves
        |
        v
MCP tools (FastMCP)  --> Amazon DynamoDB
        |
        v
Patient search, chart, timeline, follow-ups
```

The LangGraph workflow lives in `agents.py`. It's three nodes in a row: extraction, validation and patient lookup. I used LangGraph instead of plain function calls so each step is separate and easy to extend, for example by adding a step that checks medication names against a drug list.

The database operations are exposed as MCP tools in `mcp_server.py` (find patient, create patient, save consultation, update records, book appointment). The app calls them through a FastMCP client, so the same tools could be used by another agent or client without touching the database code.

## Tech stack

| Part | What I used |
|---|---|
| Language | Python |
| Frontend | Streamlit (multipage app, custom theme) |
| Speech to text | Amazon Transcribe |
| Extraction | Amazon Bedrock, Amazon Nova Micro |
| Workflow | LangGraph |
| Tools layer | MCP via FastMCP |
| Database | Amazon DynamoDB |
| Audio storage | Amazon S3 (temporary) |
| AWS SDK | Boto3 |
| Config | python-dotenv |

## AWS services used

| Service | What it does in ClinicAI |
|---|---|
| **Amazon S3** | Holds the recording just long enough for Transcribe to read it, plus the transcript JSON. Both are deleted right after. |
| **Amazon Transcribe** | Converts the recording to text, with speaker labels for doctor and patient. |
| **Amazon Bedrock** | Runs Amazon Nova Micro to turn the transcript into structured JSON. I picked Nova Micro because it's fast and cheap, and this is extraction rather than open-ended writing. |
| **Amazon DynamoDB** | Stores everything in three on-demand tables (below). |
| **AWS IAM** | Credentials and permissions for the app (I used the AWS CLI profile locally). |

### What a transcription job looks like

Every recording becomes one batch job in Amazon Transcribe. Here's one from my testing:

<img width="1686" height="823" alt="Screenshot 2026-11-26 at 6 31 51 PM" src="https://github.com/user-attachments/assets/76b6e900-7589-4e41-82ba-e942d806f284" />


- **Name**: `clinical-demo-<random id>`. The app generates a new id for every recording, so jobs never collide. The audio and transcript in S3 use the same id.
- **Status**: Complete. The app checks the job every 4 seconds and gives up after 3 minutes. This one took about 12 seconds from start to finish.
- **Language**: English, US (en-US), set by `TRANSCRIBE_LANGUAGE` in `.env`. I set it explicitly instead of using automatic language detection, because it's faster and one less thing to go wrong.
- **Input file format**: wav, at 16000 Hz. That's what the Streamlit microphone recorder produces, so no conversion is needed before upload.
- **Audio identification**: Speaker partitioning, limited to 2 speakers. This is what separates the doctor from the patient in the transcript, and it gives Nova a much better chance of telling apart who said "I've been feeling tired" and who said "take 500 mg twice a day."
- **Custom vocabulary**: none. Medication names are the weak spot here, so a custom vocabulary (or Amazon Transcribe Medical) is something I'd add next.

I used standard Transcribe rather than Transcribe Medical or AWS HealthScribe on purpose. I wanted to control the extraction step myself with Bedrock and LangGraph, and see how far a general-purpose setup could go.

DynamoDB tables (the prefix comes from `DDB_PREFIX`, default `ClinicalDemo`):
<img width="1686" height="823" alt="Screenshot 2026-11-26 at 6 13 24 PM" src="https://github.com/user-attachments/assets/b8a5c608-d551-4427-9397-30c78385a7da" />


| Table | Key | What's in it |
|---|---|---|
| `ClinicalDemoPatients` | `patient_id` | Name, date of birth, age, contact and insurance details |
| `ClinicalDemoConsultations` | `consultation_id` | The reviewed report, transcript, who approved it, when |
| `ClinicalDemoAppointments` | `appointment_id` | Confirmed follow-ups: patient, time, clinician, reason, status |

Everything runs in `us-east-1`.

## Running it yourself

### What you need

- Python 3.11 or newer
- An AWS account and the AWS CLI configured (`aws configure`)
- Access to **Amazon Nova Micro** in Bedrock (Bedrock console, then Model access, in us-east-1)
- An S3 bucket in the same region for the temporary audio

### 1. Get the code

```bash
git clone https://github.com/anushagpatel/ClinicAI.git
cd ClinicAI
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Create a `.env` file

Copy `.env.example` to `.env` and fill in your bucket:

```env
AWS_REGION=us-east-1
BEDROCK_MODEL_ID=amazon.nova-micro-v1:0
S3_BUCKET=your-bucket-name
DDB_PREFIX=ClinicalDemo
TRANSCRIBE_LANGUAGE=en-US
```

`.env` is in `.gitignore`. Don't commit it.

### 3. Create the S3 bucket and DynamoDB tables

```bash
aws s3 mb s3://your-bucket-name --region us-east-1
python -c "import database; database.setup_tables()"
```

`setup_tables()` creates the three tables (pay-per-request) if they don't already exist and waits until they're ready.

### 4. Permissions

The AWS identity running the app needs roughly this. I scoped it to my bucket and tables:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    { "Effect": "Allow", "Action": ["s3:PutObject", "s3:GetObject", "s3:DeleteObject"],
      "Resource": "arn:aws:s3:::your-bucket-name/clinical-demo/*" },
    { "Effect": "Allow", "Action": ["transcribe:StartTranscriptionJob", "transcribe:GetTranscriptionJob",
      "transcribe:DeleteTranscriptionJob"], "Resource": "*" },
    { "Effect": "Allow", "Action": "bedrock:InvokeModel",
      "Resource": "arn:aws:bedrock:us-east-1::foundation-model/amazon.nova-micro-v1:0" },
    { "Effect": "Allow", "Action": ["dynamodb:GetItem", "dynamodb:PutItem", "dynamodb:UpdateItem",
      "dynamodb:Scan", "dynamodb:TransactWriteItems", "dynamodb:CreateTable", "dynamodb:DescribeTable",
      "dynamodb:ListTables"], "Resource": "*" }
  ]
}
```

`CreateTable` and `ListTables` are only needed for the one-time setup in step 3.

### 5. Run it

```bash
python -m streamlit run app.py
```

It opens at `http://localhost:8501`. Use `python -m streamlit` rather than plain `streamlit`. I lost some time to a different Streamlit install on my machine getting picked up instead of the one in `.venv`.

### Project layout

```text
app.py              entry point: navigation, sidebar, top search bar
ui.py               shared styling and layout helpers
pages/              home, consultation, patient search, patient chart
shared.py           the report review window and save logic
agents.py           LangGraph workflow (extract -> validate -> lookup)
aws_services.py     Transcribe and Bedrock calls
mcp_server.py       MCP tools for reading and writing records
database.py         DynamoDB access
config.py           settings from .env
.streamlit/         theme
```

## Cost

On a small demo this costs very little. DynamoDB is on-demand, Nova Micro is one of the cheapest Bedrock models, and audio is deleted right away so S3 storage stays near zero. Transcribe is the main cost, and it's billed per second of audio. If you're done testing, delete the three tables and the bucket.

## What could it be worth

Rough numbers, not measured: if a doctor sees 20 patients a day and this saves 3 minutes of typing per visit, that's an hour a day. Over 220 working days that's about 220 hours a year per doctor. Real savings depend on how accurate the notes are and how long reviewing them takes, which I haven't measured.

## What I ran into

- Getting Transcribe and S3 to work together: the job reads from S3 and writes back to S3, so the bucket, region and permissions all have to line up.
- Nova sometimes returns `null` for whole sections (no follow-up, no uncertainties), and the first version of my validation step crashed on that.
- Telling apart "I'd like to come back next week" and "your appointment is booked for Tuesday at 10." I ended up keeping requests and bookings completely separate and making booking a manual step.
- Duplicate patients. If a name is spoken slightly differently or the date of birth is missing, a second record can get created. You can see this in my own test data. Better matching is on the list below.

## What I'd do next

- Live transcription while the conversation is happening, instead of after
- A custom vocabulary (or Transcribe Medical) so medication names come through correctly
- Doctor sign-in and roles
- Better patient matching and duplicate detection
- Checking medication names and doses against a drug database
- An audit log and version history for edited notes
- Measuring how accurate the notes are and how much time they actually save

Built by Anusha Patel for an AWS hackathon.
