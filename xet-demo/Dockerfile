# Throwaway image for measuring Xet deduplication: one big dependency layer,
# then v2 bumps a single package. Not part of the template.
FROM python:3.12-slim
ARG PANDAS_VERSION=2.2.2
RUN pip install --no-cache-dir --no-compile numpy==2.1.3 scipy==1.14.1 pyarrow==18.1.0 scikit-learn==1.5.2 pandas==${PANDAS_VERSION}
CMD ["python", "-c", "import pandas; print('pandas', pandas.__version__)"]
