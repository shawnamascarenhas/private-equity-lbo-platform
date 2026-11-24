# Deployment

## Streamlit Community Cloud

1. Push the repository to GitHub.
2. Create a Streamlit Community Cloud application from the repository.
3. Set the main file to `app.py`.
4. Use Python 3.11.
5. Deploy without secrets; the current model uses only local synthetic data.

The repository-level `requirements.txt` contains all application dependencies.

## Docker

Build the image:

```bash
docker build -t lbo-investment-platform .
```

Run the container:

```bash
docker run --rm -p 8501:8501 lbo-investment-platform
```

Open `http://localhost:8501`.

The image includes a health check against Streamlit's `/_stcore/health` endpoint.

## Continuous integration

The GitHub Actions workflow in `.github/workflows/test.yml`:

1. installs the package;
2. runs the automated tests;
3. generates the model-validation report; and
4. starts Streamlit and verifies its health endpoint.

## Pre-deployment checklist

- Run `./scripts/verify_project.sh` successfully.
- Confirm that the default input workbook is included.
- Confirm that no confidential company information is present.
- Review the educational-use disclaimer.
- Test an uploaded workbook using the documented schema.
- Check mobile and desktop rendering on the target service.

External deployment is intentionally not performed automatically. Publishing requires selecting a hosting service and, where applicable, authorizing access to the destination account or repository.
