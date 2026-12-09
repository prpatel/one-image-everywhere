FROM python:3.12-slim

# Spaces run containers as uid 1000; doing the same here keeps behaviour identical everywhere.
RUN useradd -m -u 1000 user
USER user
WORKDIR /home/user/app

COPY --chown=user app.py .

# Change only these lines for v2: everything above is reused, so the push uploads almost nothing.
ENV APP_IMAGE=cr.hf.co/prpatel/one-image-everywhere \
    APP_VERSION=v1

EXPOSE 7860
CMD ["python", "app.py"]
