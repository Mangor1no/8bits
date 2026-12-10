# The art build's Python (Pillow, numpy, scipy, scikit-image) for parts the Mac's Python can't run.
# Run by scripts/art. Node is included for the pixelfx effects part (build.py vfx).
FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends nodejs && rm -rf /var/lib/apt/lists/* \
 && pip install --no-cache-dir pillow numpy scipy scikit-image
WORKDIR /work/art/src
ENTRYPOINT ["python3", "build.py"]
