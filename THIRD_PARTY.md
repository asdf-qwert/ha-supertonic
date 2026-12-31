# Third-party software and model terms

The [MIT license](LICENSE) covers this project's original code. This is an independent community app. Home Assistant and Supertone do not sponsor it.

## Model and voices

The Git repository contains no weights or voice styles. The Docker build downloads unmodified [Supertonic 3 model files and F1–F5, M1–M5 by Supertone](https://huggingface.co/Supertone/supertonic-3/tree/3cadd1ee6394adea1bd021217a0e650ede09a323) from that revision and validates each SHA-256 digest. The image includes the original license in `/app/model/LICENSE`.

The model is subject to the [BigScience Open RAIL-M license](https://huggingface.co/Supertone/supertonic-3/blob/3cadd1ee6394adea1bd021217a0e650ede09a323/LICENSE), including **all use restrictions in Attachment A**. You must comply with those restrictions when using the model. Review the license before installation. If you distribute model files, a built image containing them, or offer hosted access, follow Section 4, including downstream notices, attribution, a license copy and enforceable use restrictions. This repository's workflow builds for testing only and does not publish images.

## Software

Dependencies keep their respective licenses. The [Supertonic Python SDK](https://pypi.org/project/supertonic/1.3.1/) and [Wyoming](https://github.com/rhasspy/wyoming) use MIT. [num2words](https://github.com/savoirfairelinux/num2words) uses LGPL. See [runtime pins](supertonic/requirements.txt) and the corresponding package distributions for full notices. The Docker base, system libraries, ONNX Runtime, NumPy and transitive dependencies are installed separately during build.
