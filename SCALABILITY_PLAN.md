# ConsultBae - Scalability Plan for 5,000 Gig Workers

## Scenario

If the audio collection app is launched to 5,000 gig workers over a single
weekend, the current prototype would work for a small number of users but
would not be suitable for a production-scale launch without changes.

## What Would Break First?

### 1. Local File Storage

The current application stores uploaded audio files on the application
server. This is the first major scalability problem.

With thousands of workers uploading audio, local disk space can fill quickly.
If the application is restarted or moved to another server, locally stored
files may also become unavailable.

### 2. Upload Traffic

Thousands of users may upload audio at the same time. Large files can create
high network and server load.

A single Flask application handling all uploads directly would become a
bottleneck during peak traffic.

### 3. Audio Processing

The application currently runs FFmpeg/FFprobe processing when an audio file is
submitted.

Running metadata extraction and loudness analysis for thousands of files at
the same time could consume significant CPU and memory and slow down requests.

### 4. Database Load

The prototype uses SQLite. SQLite is suitable for the assignment and a small
application, but concurrent production writes from thousands of workers would
make it a poor choice.

A production deployment should use a managed PostgreSQL or MySQL database.

### 5. Duplicate Submissions

Workers may accidentally upload the same recording more than once.

The system should detect duplicates using a combination of worker identity,
file hash, filename/metadata and submission information.

### 6. Failed Uploads and Processing

Some uploads may be interrupted or FFmpeg processing may fail.

The system should not lose the submission. Failed processing should be tracked
and retried instead of returning a permanent failure to the worker.

## Changes Before Launch

### Storage

Move audio files from local disk to object storage such as Amazon S3 or another
S3-compatible storage service.

The database should store the object key/URL and metadata instead of storing
large audio files directly.

### Upload Architecture

Use direct or pre-signed uploads so that workers upload files directly to
object storage instead of sending every large file through the Flask server.

This reduces application-server bandwidth and improves scalability.

### Background Processing

Move FFmpeg/FFprobe processing into a background worker queue.

The upload request should finish quickly after the file is safely stored.
Metadata extraction and loudness analysis can then happen asynchronously.

### Database

Replace SQLite with PostgreSQL or another production relational database.

Add indexes on worker identifiers, phone/email fields, file hashes and
submission timestamps.

### Duplicate Protection

Generate a SHA-256 hash for every uploaded file.

Use the hash together with worker identity and submission information to detect
duplicate uploads.

### Reliability

Add upload validation, retry handling, processing status fields and error
logging.

A submission should have states such as:

- uploaded
- processing
- completed
- failed
- retrying

### Cost Control

Audio files can consume significant storage and bandwidth.

Before launch, set upload-size limits, restrict supported formats, compress or
normalize audio when appropriate, configure storage lifecycle rules and
monitor storage and processing costs.

## Expected Production Architecture

Worker Browser
        |
        v
Application / API
        |
        +------> PostgreSQL
        |
        +------> Object Storage
        |
        +------> Job Queue
                    |
                    v
              Audio Workers
              FFmpeg/FFprobe
                    |
                    v
             Metadata Database

## Launch Checklist

Before launching to 5,000 workers:

- Use object storage instead of local disk.
- Use PostgreSQL instead of SQLite.
- Add background audio-processing workers.
- Add duplicate detection using file hashes.
- Add upload size and format validation.
- Add retries for failed processing.
- Add monitoring and error logging.
- Test concurrent uploads before launch.
- Monitor storage, CPU, memory, bandwidth and processing cost.

## Conclusion

The biggest risks are local file storage, synchronous audio processing,
concurrent uploads and SQLite concurrency. The prototype is sufficient for
demonstration, but a production launch should separate file storage,
application requests, background processing and database operations. This
architecture would make the system more reliable and easier to scale beyond
5,000 workers.