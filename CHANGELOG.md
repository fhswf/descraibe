# Changelog

## [1.1.0](https://github.com/fhswf/descraibe/compare/v1.0.0...v1.1.0) (2026-12-03)


### Features

* add delete functionality for persons and update person timeline metrics during face merging ([7ad2fb3](https://github.com/fhswf/descraibe/commit/7ad2fb324b22d7c2e6862fe2478813c13a92486d))
* add edit dialog for person cards ([8816e15](https://github.com/fhswf/descraibe/commit/8816e15d37f811f9cd9e44bb8b9f7c6ccc314138))
* add FaceNet embedding-based person tracking ([e6f3a4b](https://github.com/fhswf/descraibe/commit/e6f3a4bdd5ed9a74d2d55d4bddc39cfecefa61ab))
* add FaceNet person tracking and edit dialog ([10ca46d](https://github.com/fhswf/descraibe/commit/10ca46d94e6d3f8e8aa8ed2edcb17982f5ffcdd9))
* add fallback to disk lookup for face images missing from job metadata ([232ff17](https://github.com/fhswf/descraibe/commit/232ff17d177aca82f171ca09d8301cc3bc0bc786))
* add Person Analysis module for automated person detection and tracking ([5ff43d0](https://github.com/fhswf/descraibe/commit/5ff43d0ce3612931b8f48c9867314858ff2deacc))
* add Person Analysis module for automated person detection and tracking ([7bee32c](https://github.com/fhswf/descraibe/commit/7bee32c4b4361fb3a41111142a8d7938e70db4de))
* add person filtering and merge UI ([036c5c6](https://github.com/fhswf/descraibe/commit/036c5c622af47152e24b0091858b90d277e0ee87))
* add person filtering and merge UI ([40eea20](https://github.com/fhswf/descraibe/commit/40eea205d65bdf53260e9ea669cef186c9983ef0))
* add person merge suggestions to UI and update dialog component styling ([d440977](https://github.com/fhswf/descraibe/commit/d4409776d74e4e37de88c097cacae7de5e446f80))
* Add person similarity management and reference embedding storage ([3496291](https://github.com/fhswf/descraibe/commit/3496291c3fb959b35b0f8da3cabc9df412a20380))
* add support for splitting faces and implement similarity caching for performance optimization ([8442fa6](https://github.com/fhswf/descraibe/commit/8442fa61d73ca2eb3c2ce98ead45de9a16f2aa6e))
* display person analysis results with cards ([74d2e4b](https://github.com/fhswf/descraibe/commit/74d2e4bcccc80d19035b5c490117528671d2fe24))
* enhance person similarity calculations and update related documentation ([ed96f0e](https://github.com/fhswf/descraibe/commit/ed96f0ec1eeebe527f1ebe593ed95a8f7eaa73c9))
* **frontend:** migrate from JavaScript to TypeScript ([b287631](https://github.com/fhswf/descraibe/commit/b287631c4ba5a770a5352854c958a8aa2541aedb))
* **frontend:** migrate from JavaScript to TypeScript ([b17a541](https://github.com/fhswf/descraibe/commit/b17a541b07036352e0418ef16d43f72b00405e52))
* **k8s:** configure Hugging Face model hub token ([085bea7](https://github.com/fhswf/descraibe/commit/085bea701335962d34236d457033b74431733aba))
* **persons:** add bounded worker pools to person stages ([08e681e](https://github.com/fhswf/descraibe/commit/08e681ed8e5fbc1a65f57bee9da31bd58c479fcd))
* **persons:** add cancellation and progress controls ([38ab551](https://github.com/fhswf/descraibe/commit/38ab5514cd7b2920e34aeed0af8b2b027a345c29))
* **persons:** add cancellation and progress controls ([10225b1](https://github.com/fhswf/descraibe/commit/10225b1926a357f9e2be0d2249adf5f1b4f4217e))
* **persons:** add configurable person guidance to AD generation ([c48a7c6](https://github.com/fhswf/descraibe/commit/c48a7c6f180a505431ccae055d4bd7b5adde2bd0))
* **persons:** add function editing and configurable analysis settings ([c188376](https://github.com/fhswf/descraibe/commit/c188376e326cba159b573736ebabf904754efcf4))
* **persons:** batch RF-DETR tracking and report utilization ([fb9f844](https://github.com/fhswf/descraibe/commit/fb9f844e3b7b829dbc59ec0b52657fc855626cd2))
* **persons:** improve person management dialog ([e0c0c44](https://github.com/fhswf/descraibe/commit/e0c0c44e87e3b336ae8844ad9bdb6fd78ed8f487))
* **persons:** improve person management dialog ([bd8332f](https://github.com/fhswf/descraibe/commit/bd8332fdeb0f793131d7f20cc5221507cccf54e7))
* **persons:** sample tracking frames and finalize review integration ([d13d377](https://github.com/fhswf/descraibe/commit/d13d377c3a528ea6f82c43ac404790c876781afa))
* **persons:** use configured OpenAI model for attributes ([0d4f3ec](https://github.com/fhswf/descraibe/commit/0d4f3ec35a3f890e6d639daec7f7aff04711db25))
* **preview:** add original audio ducking control ([37e7056](https://github.com/fhswf/descraibe/commit/37e705612c034ae4885815021136ccc837cfe52e))
* **progress:** add task modal stats and dismissal ([aa40662](https://github.com/fhswf/descraibe/commit/aa4066279e82cf7cdf46bafbd6ca14f9f16489e8))
* **transcription:** migrate to PyTorch Whisper on CUDA 13 ([0291727](https://github.com/fhswf/descraibe/commit/0291727efb6712addcc0df8a729433120c317512))
* **transcription:** reuse VAD speech intervals ([4ffefcf](https://github.com/fhswf/descraibe/commit/4ffefcf7b48dc22517d37a4054a660b3269478d6))
* **tts:** add HD default and selectable standard model ([d8559b6](https://github.com/fhswf/descraibe/commit/d8559b6f4a4aef696961f1ec00df00e4885deb73))


### Bug Fixes

* add progress reporting to person tracking step ([7b6229b](https://github.com/fhswf/descraibe/commit/7b6229b547f10d50395578ec9ba102f6427d2008))
* **auth:** replace deprecated Authlib JOSE usage ([54fc816](https://github.com/fhswf/descraibe/commit/54fc816e7ab7cc9423ccef121980c251a1d0a515))
* **auth:** replace deprecated Authlib JOSE usage ([0d2e645](https://github.com/fhswf/descraibe/commit/0d2e645400a9c8b7efb5444e015721fa2b62290c))
* auto-download YuNet model if not present ([4c008d9](https://github.com/fhswf/descraibe/commit/4c008d99fba63dc2d6287baed2544cc8cd4a43cf))
* auto-download YuNet model if not present ([93fe925](https://github.com/fhswf/descraibe/commit/93fe925ec7684f0f1d0bdbfb45a8afab09866a36))
* **backend:** defer person similarity work during startup ([f09e8a4](https://github.com/fhswf/descraibe/commit/f09e8a432243c643be3de13c6997d3d63f217fd8))
* **backend:** defer person similarity work during startup ([e76c2a3](https://github.com/fhswf/descraibe/commit/e76c2a341ba831983403c9e72efe1a8aaaa4fba7))
* **backend:** keep saved job selection responsive ([6764964](https://github.com/fhswf/descraibe/commit/6764964b37d936593cab6551de934006fcb560da))
* **backend:** keep tracking startup requests responsive ([4ede2f6](https://github.com/fhswf/descraibe/commit/4ede2f685476707af4fa7090733cf6b1d274e90d))
* **backend:** keep tracking startup requests responsive ([387b34f](https://github.com/fhswf/descraibe/commit/387b34fb9fbbdac1e16fd09409c3843e14837ff5))
* **ci:** run frontend Playwright suite ([93a95e8](https://github.com/fhswf/descraibe/commit/93a95e8641a7fb0e915bbc7972aa544d644cbe68))
* correct step numbering in useJob hook ([b6c0f8a](https://github.com/fhswf/descraibe/commit/b6c0f8ab2509490c5107af583170dda522795d41))
* correct step numbering in useJob hook ([3e44242](https://github.com/fhswf/descraibe/commit/3e44242d7a377ed628797a8e0bd8c03815c33108))
* **frontend:** hide excluded tracks in assignment dialog ([8767841](https://github.com/fhswf/descraibe/commit/87678411e228d7bb697e25433e936e7d6e333af0))
* **frontend:** log client errors and clear lint failures ([3980339](https://github.com/fhswf/descraibe/commit/3980339e2c2e56a8fe21db000dbd927085f6f4c4))
* **frontend:** preserve person similarities after merge ([64e68c5](https://github.com/fhswf/descraibe/commit/64e68c5a4f7b0b1b010d78e937e0d09d1a8da59b))
* **frontend:** preserve person similarities after merge ([ef1220d](https://github.com/fhswf/descraibe/commit/ef1220d9bbc6fd3fed829951c862e7edd6820136))
* **gpu:** require CUDA for deployed RF-DETR ([0cbb772](https://github.com/fhswf/descraibe/commit/0cbb772a3c97299b124974fbeec7287d41446166))
* **gpu:** require CUDA for deployed RF-DETR ([aebb4cf](https://github.com/fhswf/descraibe/commit/aebb4cf47c66643ec2586b0355dc4f8504eb9640))
* Guard onMergeFaces prop in PersonCard ([48abd5d](https://github.com/fhswf/descraibe/commit/48abd5d3321c2405d1a3640e6d2db37d40fa35ed))
* handle corrupted YuNet model - auto-delete and re-download ([cd5b416](https://github.com/fhswf/descraibe/commit/cd5b416dc5ae696f2e74611720915d5e9e0a23a7))
* handle corrupted YuNet model - auto-delete and re-download ([59bfbf3](https://github.com/fhswf/descraibe/commit/59bfbf3b025fdb9cad37fcd9231a5fedf899e807))
* **k8s:** update OpenAI SealedSecret to resolve decryption issues ([dcb238e](https://github.com/fhswf/descraibe/commit/dcb238e7311a36e8e2a6973d6a52ff2be9429507))
* **k8s:** update OpenAI SealedSecret to resolve decryption issues ([515e07a](https://github.com/fhswf/descraibe/commit/515e07a4da41297e9207b25285370830646d92f8))
* **k8s:** use NVIDIA runtime for backend pods ([2415261](https://github.com/fhswf/descraibe/commit/2415261cce12717c76d28ae79f34667c8d1c5ac4))
* **persons:** exclude manually rejected faces from clustering constraints ([e912505](https://github.com/fhswf/descraibe/commit/e912505a98e77307cb3daa1725c667fe67ea5de9))
* **persons:** exclude reviewed frames from attribute selection ([0138fa4](https://github.com/fhswf/descraibe/commit/0138fa4a8a5ad3934ff45f3d057c7e82fc57b8de))
* **persons:** preserve split preview images and defer tracking fetch ([7e5c71a](https://github.com/fhswf/descraibe/commit/7e5c71ac204c42c374fe4bba6fbeda70e2d6952c))
* **persons:** reduce review payload and duplicate projection ([410b336](https://github.com/fhswf/descraibe/commit/410b33684d7d7d0d14efb7f0b81a77004ccec3f7))
* **persons:** restrict track splits to visible observations ([c7b772e](https://github.com/fhswf/descraibe/commit/c7b772ef66bc6ddf86fca0a6c51b3a3940229f5e))
* **persons:** reuse scene boundaries and correct settings model list ([4cfb072](https://github.com/fhswf/descraibe/commit/4cfb07286dda702bc01dbbba5665b37f2e569a59))
* **persons:** select one small image when height filter excludes all ([227c81d](https://github.com/fhswf/descraibe/commit/227c81d79cd9f7f861c4b283059195aff9176bbb))
* **preview:** avoid setState in ducking effect ([1ab2575](https://github.com/fhswf/descraibe/commit/1ab2575d8748181992a97c770fc195390926f686))
* **prompts:** migrate saved notebook prompt settings ([3f872b4](https://github.com/fhswf/descraibe/commit/3f872b4fa9ce12148dd4cad6c61aada6777c1a7e))
* **prompts:** replace persisted notebook template ([2155a34](https://github.com/fhswf/descraibe/commit/2155a34e8ee25d25ad9c186fcfed076163df31a6))
* resolve React error [#310](https://github.com/fhswf/descraibe/issues/310) in StepPersons ([4e3dbd9](https://github.com/fhswf/descraibe/commit/4e3dbd9132363ba0642d04e8ef06064d31642fc5))
* resolve React error [#310](https://github.com/fhswf/descraibe/issues/310) in StepPersons ([c5eb0fb](https://github.com/fhswf/descraibe/commit/c5eb0fb55c58fd98d434fdb4dd92474493e7dedb))
* show StepPersons for currentStep &gt;= 5 (not just === 5) ([17e3857](https://github.com/fhswf/descraibe/commit/17e385753e56f1059cf0a7b3b1d2d312472b49d7))
* **transcription:** bypass outdated PyAV decode kwargs ([ff45a7d](https://github.com/fhswf/descraibe/commit/ff45a7d6890ec815716297471e0684b0430c74ac))
* **transcription:** cap PyAV at compatible versions ([daa3525](https://github.com/fhswf/descraibe/commit/daa3525f5b052a72e8576505aadb2239ba761a12))
* **transcription:** load CUDA 12 libraries and log worker errors ([ee22e57](https://github.com/fhswf/descraibe/commit/ee22e57d02c835c30b4e1e8ec6062ffc9483b187))
* update dependencies to resolve metadata_errors in av.open() ([6fb209d](https://github.com/fhswf/descraibe/commit/6fb209d90d6493366a93eb776b32f32ed3269019))
* update PyTorch base image to CUDA 13.0 ([2f8a405](https://github.com/fhswf/descraibe/commit/2f8a40549c2330de8ef984838bd73910b4e96d4c))
* update PyTorch base image to CUDA 13.0 ([ebeeb1d](https://github.com/fhswf/descraibe/commit/ebeeb1db1a3ca5147c53294a0b34411b3ed481bb))
* update YuNet model URL to opencv_zoo (2026may version) ([5200f96](https://github.com/fhswf/descraibe/commit/5200f96f876fc8fcd859e55bf12f3fe32a2a4f88))
* update YuNet model URL to opencv_zoo (2026may version) ([5e9fb56](https://github.com/fhswf/descraibe/commit/5e9fb56f80c3c76ebcaeab4c09164a9434026d58))
* use correct GitHub LFS URL for YuNet model download ([fd42757](https://github.com/fhswf/descraibe/commit/fd42757f318f9e6481676fe04d6fcf9b5aae31d4))
* use correct GitHub LFS URL for YuNet model download ([1075917](https://github.com/fhswf/descraibe/commit/10759179cdee33a8cc5c9e4af55e96e20a1d1204))
* use fetch instead of non-existent apiFetch in StepPersons ([#25](https://github.com/fhswf/descraibe/issues/25)) ([416125f](https://github.com/fhswf/descraibe/commit/416125fd91a16426819828fc2024540dc6cebce7))
* use job_id instead of id for persons API call ([ef90d17](https://github.com/fhswf/descraibe/commit/ef90d179dac36f22edd2b922d661498bad6d494c))
* use OpenCV FaceDetectorYN for proper YuNet face detection ([9a63982](https://github.com/fhswf/descraibe/commit/9a639829e445eb6163380f90ad3c6c8b0e3675e7))
* use OpenCV FaceDetectorYN for proper YuNet inference ([4400038](https://github.com/fhswf/descraibe/commit/440003842ff0cac5309088eddfc01386902a37a3))
* **vad:** avoid interactive Silero trust prompt ([e6942e2](https://github.com/fhswf/descraibe/commit/e6942e29dec987d15b47fef05286f9f0829584a6))


### Documentation

* add AGENTS.md with developer and contribution guidelines ([42ae839](https://github.com/fhswf/descraibe/commit/42ae8394ec42537d2dc99da9d26240e08d27909e))
* add citation metadata ([84b06ab](https://github.com/fhswf/descraibe/commit/84b06ab60ddf2e95f1df46d4bf9a716caf618b25))
* add contributors to citation metadata ([b5c9fc0](https://github.com/fhswf/descraibe/commit/b5c9fc0b4f73a1c37ca39f17a6b8d7e90b2de435))
* **persons:** add worker pool implementation plan ([b332d50](https://github.com/fhswf/descraibe/commit/b332d50e164f92f5b6892e9ed8a22a805d06d902))
* **persons:** clarify cached fallback crops ([0072901](https://github.com/fhswf/descraibe/commit/0072901887fdc7c2a26b985f1b92a7de41e8b16f))
* update AI agent guidelines for task management and workflow rules ([c72d12a](https://github.com/fhswf/descraibe/commit/c72d12a1f45690d1c4b322d828b50f673987f1c2))

## [1.0.0](https://github.com/fhswf/descraibe/compare/v0.23.0...v1.0.0) (2026-06-27)


### ⚠ BREAKING CHANGES

* add unit tests for backend and frontend

### test

* add unit tests for backend and frontend ([8f77948](https://github.com/fhswf/descraibe/commit/8f77948a1267951927fe430bef714672b4f7e9c3))


### Features

* **k8s:** add gpt-5.5 preset option to ConfigMap ([ce79b82](https://github.com/fhswf/descraibe/commit/ce79b827c27934a8ea042d9c85853aa65e2966ac))

## [0.23.0](https://github.com/fhswf/descraibe/compare/v0.22.3...v0.23.0) (2026-06-09)


### Features

* add _load_available_models() and extend /api/system_info endpoint ([c32e5c7](https://github.com/fhswf/descraibe/commit/c32e5c790b38216ebaad3b4bc20a38908a044b6e))
* Add `store=True` to `llm.generate` calls to enable response storage. ([fcefe7c](https://github.com/fhswf/descraibe/commit/fcefe7c6e0d093dd4dffb8b5858a3fc6f53ce44f))
* Add ArgoCD annotations for GitHub deployment notifications and an external link. ([16866af](https://github.com/fhswf/descraibe/commit/16866af86d98b24614b869493b04b10f9c3fd969))
* Add configurable syllables per second parameter to the UI and update its default value to 6.0 across the application. ([b25fa9e](https://github.com/fhswf/descraibe/commit/b25fa9e7518df98d25136ce99d6f6d6e0c076f46))
* Add disk fallback to `get_job` to load jobs from disk if not found in memory. ([31e591c](https://github.com/fhswf/descraibe/commit/31e591cd3f4d3e018a47a79d9532ff6d81288059))
* Add GitHub deployment creation for releases and remove ArgoCD deployment notification subscription. ([d2c8961](https://github.com/fhswf/descraibe/commit/d2c896185528971b8d5c83108b2df3bce0bb1e6f))
* add itsdangerous dependency to project ([8dc7f84](https://github.com/fhswf/descraibe/commit/8dc7f847e21871762687a5d0a6c0893e460993b4))
* Add Kubernetes deployment configurations and enhance image extraction with timestamp handling, blur detection, and refined frame selection. ([2a915a8](https://github.com/fhswf/descraibe/commit/2a915a8ac7fc6dd4f9632fb148edc7ef9344e1c6))
* add OIDC configuration and secrets for authentication ([cad1a46](https://github.com/fhswf/descraibe/commit/cad1a465a83f598ab1251e1c501f566f59e02f8d))
* Add scene detection progress reporting and frame count functionality ([bab6606](https://github.com/fhswf/descraibe/commit/bab6606731e2650e7fd5a28be0c42f2178b69801))
* Add transcript context handling and previous AD context to GPT description ([df13084](https://github.com/fhswf/descraibe/commit/df130845f7d5933b8eba0cf386945dd06b5cee14))
* Add TTS generation and final video export functionality, including a new backend pipeline and frontend step. ([dcb5a26](https://github.com/fhswf/descraibe/commit/dcb5a26806b89f4b767ea3a9107544140c3179f6))
* add webapp for the AD process ([9def641](https://github.com/fhswf/descraibe/commit/9def641f881646b6e6e6810a653fc23104f71564))
* Add workflow_dispatch trigger to the release-please workflow. ([6ac9b4c](https://github.com/fhswf/descraibe/commit/6ac9b4ca795bd39e1abe611ac4080f907fa71ae8))
* centralize progress display into a new `GlobalProgress` component and refactor step components to use global progress state. ([0283003](https://github.com/fhswf/descraibe/commit/0283003f203188e0f9d25ddbd44160d4d3134346))
* Configure Playwright to automatically start the Flask backend and update `package.json` test scripts and module type. ([68b761f](https://github.com/fhswf/descraibe/commit/68b761f5dd659399dcfe0c031686a3cd20a24736))
* decouple frontend and backend into separate Docker containers and Kubernetes deployments ([4ad43f1](https://github.com/fhswf/descraibe/commit/4ad43f1a91fd1d44237dbb6f7fe823cae34fca7f))
* Display application version in the UI and update package versions. ([82460dd](https://github.com/fhswf/descraibe/commit/82460ddfd2284769759dd8d8fe2b6f780c1cab31))
* Display storage quota information in the frontend ([e740f72](https://github.com/fhswf/descraibe/commit/e740f72a9b1f79634e8fd950c11b08ce939a8be0))
* editing of ad slots ([4eda520](https://github.com/fhswf/descraibe/commit/4eda52010753b6c3f266ad7169754aaafa5a2147))
* Enhance audio extraction process in VAD pipeline ([e740f72](https://github.com/fhswf/descraibe/commit/e740f72a9b1f79634e8fd950c11b08ce939a8be0))
* Enhance error handling and text management in GPT processing and SRT widget ([90dbcae](https://github.com/fhswf/descraibe/commit/90dbcae6190605b93cced62ffa15ecd92dc3f478))
* enhance error handling in UI ([5bf0671](https://github.com/fhswf/descraibe/commit/5bf067167a47b4943cb830629f83f2c5a17ab173))
* enhance transcription process with progress tracking and job status updates ([188f054](https://github.com/fhswf/descraibe/commit/188f054705a4b355d2623ad423e51fefecc3a85a))
* Enhance video handling by introducing displayedVideo state and updating VideoTimeline to use timelineJobData ([8219146](https://github.com/fhswf/descraibe/commit/82191462aef2c79e6b1e5671bd6b5e658b029827))
* enhance video timeline UI with updated Wavesurfer styles, improved AD slot appearance, and interactive image thumbnails. ([ad6fac2](https://github.com/fhswf/descraibe/commit/ad6fac25cca106412e7254c943d6d6e2fe5f758c))
* Extend session manager to include original video filename and SHA256 ([e740f72](https://github.com/fhswf/descraibe/commit/e740f72a9b1f79634e8fd950c11b08ce939a8be0))
* Implement asynchronous slot generation with progress tracking and dedicated UI updates. ([dfbfdcd](https://github.com/fhswf/descraibe/commit/dfbfdcda58e4c7881bb1b41cec70ee8c5cf962e2))
* Implement auto-loading of GPT prompts from a mounted directory, configured via Kubernetes ConfigMap. ([1747dc6](https://github.com/fhswf/descraibe/commit/1747dc6187932a9bf6402b1bc7ad6c24b7620c8d))
* implement chunked video upload functionality and enhance progress tracking ([d54c198](https://github.com/fhswf/descraibe/commit/d54c19810a5f495798439028abb68fa9d3bbc152))
* Implement consecutive error handling in GPT generation and add corresponding tests ([bbb23dd](https://github.com/fhswf/descraibe/commit/bbb23dd7813f2a4f01303ed58f485e1fd6824e87))
* Implement detailed progress reporting for audio extraction and transcription, including UI updates. ([7ef9f97](https://github.com/fhswf/descraibe/commit/7ef9f97abebac0f9745eb671ea339d35579380ce))
* Implement GPU detection and utilization for transcription, displaying the status in the frontend UI. ([740635a](https://github.com/fhswf/descraibe/commit/740635acc68a4d54c95ec19cd3fc0a0817a06d91))
* Implement in-process event bus for pub/sub with event replay ([e740f72](https://github.com/fhswf/descraibe/commit/e740f72a9b1f79634e8fd950c11b08ce939a8be0))
* Implement job state persistence to disk, add ArgoCD deployment manifests, and include new tests for session management and VAD. ([bbd58e2](https://github.com/fhswf/descraibe/commit/bbd58e2bbb726cb285f49c2559963e3ca81bb6bb))
* implement job summary streaming and enhance upload progress tracking ([be89cf7](https://github.com/fhswf/descraibe/commit/be89cf78ee5fc9fbff817e69d245cd672275639e))
* Implement model-specific parameters for temperature, max tokens, and detail, including fixed temperature for reasoning models. ([b728d2a](https://github.com/fhswf/descraibe/commit/b728d2ac87ff2547bf32dcb65112c3808430aeb7))
* implement per-job logging to a dedicated file and expose it via API. ([58c8434](https://github.com/fhswf/descraibe/commit/58c8434cf1e197dd2b0ef66225331316cfe3970d))
* Implement relational data store with PostgreSQL and file fallback ([3903d8a](https://github.com/fhswf/descraibe/commit/3903d8a84b37ce2dd81b62c581c6bf4179832095))
* Implement resumable chunked file uploads with dedicated backend endpoints for initialization, status, and chunk handling. ([15bbe0a](https://github.com/fhswf/descraibe/commit/15bbe0add464af41cf6e1ffbc2e9bfc17b15907c))
* Implement session restoration and reset in the frontend, and update VAD audio loading to use soundfile. ([f9223bd](https://github.com/fhswf/descraibe/commit/f9223bde193b8090a8a0c1c835b90820fc6fcc04))
* implement theme selection and update styling variables ([c94c010](https://github.com/fhswf/descraibe/commit/c94c010b1d3f805ce4920d47c8af120592bdaf75))
* implement user menu with login/logout functionality and auto-save for SRT texts ([205bcfa](https://github.com/fhswf/descraibe/commit/205bcfa215001462b991628564158a4971d48f5a))
* implement uv-based dependency locking. ([4527471](https://github.com/fhswf/descraibe/commit/45274717bee6d497b13ecc96d98c0c6624592962))
* implement video caching mechanism and enhance progress tracking in image extraction ([501372b](https://github.com/fhswf/descraibe/commit/501372b20fd4ea667856cf9c8a382880637b7810))
* Improve model selection handling in ConfigModal and JobProvider ([b183f6c](https://github.com/fhswf/descraibe/commit/b183f6caa3e026bbaf478a55aa03dab831a33e89))
* Improve video timeline image visibility by increasing component heights. ([760ef5a](https://github.com/fhswf/descraibe/commit/760ef5a1ce5a9d36dc9bcdf9408fe688369e52f7))
* introduce a new configuration modal to manage pipeline parameters and models for all steps, replacing the old prompts step. ([a809f50](https://github.com/fhswf/descraibe/commit/a809f50d069b53ef03411308e43cdb95161d53a1))
* Introduce a new React/Vite frontend application featuring a multi-step UI for audiodescription job management, and update backend integration. ([2f83799](https://github.com/fhswf/descraibe/commit/2f8379905edf5d1f2a1518c314872fe5da4dc29e))
* Introduce environment variables for frontend build configuration ([e740f72](https://github.com/fhswf/descraibe/commit/e740f72a9b1f79634e8fd950c11b08ce939a8be0))
* **k8s:** add SealedSecrets for OpenAI API keys in staging and release environments ([69e8fde](https://github.com/fhswf/descraibe/commit/69e8fde17b525c9727553131091ea083bd09cd5f))
* **k8s:** restructure deployment configuration for staging and release environments ([8f82711](https://github.com/fhswf/descraibe/commit/8f8271111a82c6e91672eb1dd2b5591dc5bd3bff))
* Migrate Ingress configuration from Nginx to Traefik and update the host domain. ([88c84f2](https://github.com/fhswf/descraibe/commit/88c84f2875dc4949bf0f02e3608bbbc7d6aaca82))
* migrate the webapp backend from Flask to FastAPI and update associated dependencies. ([#60](https://github.com/fhswf/descraibe/issues/60)) ([5bf0671](https://github.com/fhswf/descraibe/commit/5bf067167a47b4943cb830629f83f2c5a17ab173))
* Refactor VideoTimeline to improve state management and enhance audio region handling ([e403121](https://github.com/fhswf/descraibe/commit/e403121185e1ae7b73d19810a9019ce58ca1196f))
* Replaced the custom AD audio strip UI with interactive WaveSurfer regions for audio descriptions, including playback controls, and refined image path parsing. ([a28f2f3](https://github.com/fhswf/descraibe/commit/a28f2f30e18c0a6d2b2faf7e229a17f7b5fea861))
* Standardize time display with optional hours, enhance video timeline controls and interaction, and refactor the main application layout. ([8436ea8](https://github.com/fhswf/descraibe/commit/8436ea8412d64eea193a26c00a2d03553a5393ac))
* Strip whitespace from API key in TTS generation and add corresponding test ([f765fec](https://github.com/fhswf/descraibe/commit/f765feca0ca72830154a8769c2837a0b28c82a11))
* Trigger webapp image build upon release creation and update kustomization.yaml with the new version. ([fbbce9f](https://github.com/fhswf/descraibe/commit/fbbce9ff84553d29b274743c0084211debbbc469))
* Update favicon and app logo, add custom scrollbar styling, and refactor Wavesurfer timeline integration. ([d0d7589](https://github.com/fhswf/descraibe/commit/d0d7589e79cf25a30decb31761af3175ed3258ff))
* Update GPT model references to gpt-5-mini-2025-08-07 and improve model selection handling ([f3d72ef](https://github.com/fhswf/descraibe/commit/f3d72ef3bda88fa81ec367073cc027864386f209))
* update GPU resource requests and limits to use nvidia.com/mig-3g.40gb ([1f7040a](https://github.com/fhswf/descraibe/commit/1f7040a48235d04e1949ba199f69739ccc35de0d))
* Update PVC to use ReadWriteMany access mode and ceph-filesystem storage class. ([e34de27](https://github.com/fhswf/descraibe/commit/e34de27060507006c3fb4ae10476eb69424a8695))
* update styling for various components to enhance UI consistency and introduce new overlay color variable ([df03ed7](https://github.com/fhswf/descraibe/commit/df03ed735f773b6aab1f4891dbafa352c4741602))
* user login via openid connect ([5aa4f6c](https://github.com/fhswf/descraibe/commit/5aa4f6c8e258d236a0af4e2f922af952f6f8de7e))


### Bug Fixes

* Adjust image preview styling and hover behavior in VideoTimeline to prevent overflow issues and refine positioning. ([1ca6d8e](https://github.com/fhswf/descraibe/commit/1ca6d8ef8dadcad47d0fb2bafd76dd8006471e41))
* adjust resource limits and requests for frontend deployment ([532d2be](https://github.com/fhswf/descraibe/commit/532d2be28e43b820e9b8869af37ed834075a190f))
* Change CSV export time format from milliseconds to frames using a new `_frame_time` function. ([407b6e4](https://github.com/fhswf/descraibe/commit/407b6e4af45c2fdbae3d291a0dba92341c48d8bd)), closes [#91](https://github.com/fhswf/descraibe/issues/91)
* **ci:** add packages permissions to release-please ([310c304](https://github.com/fhswf/descraibe/commit/310c3046df9e8b88e28095f446034129de254ee4))
* **ci:** correct release-please component file paths to avoid double webapp/ prefix ([61a8e69](https://github.com/fhswf/descraibe/commit/61a8e6983b390fb06e8ff9f5bcfce419381a88d7))
* **ci:** enable ghcr login fpr PRs ([db575ba](https://github.com/fhswf/descraibe/commit/db575ba9bf484a247e115e993e71a394617ed351))
* **ci:** move k8s and CHANGELOG into webapp directory for release-please tracking ([d9a27f6](https://github.com/fhswf/descraibe/commit/d9a27f6de0461a1355b0d6f883c4ace2c11df85c))
* **ci:** revert updating deployment.yaml ([4527471](https://github.com/fhswf/descraibe/commit/45274717bee6d497b13ecc96d98c0c6624592962))
* **ci:** use path-prefixed outputs for release-please tags ([e5873de](https://github.com/fhswf/descraibe/commit/e5873de7bb6b197144f975f368e0055c5a23b90e))
* **ci:** use repository root as release-please package path to pick up all commits ([1d79241](https://github.com/fhswf/descraibe/commit/1d792419536bf2f50cb7a1f925db2815df455b44))
* **config:** replace presets with full environments structure from notebook gpt_config.yaml ([2361ace](https://github.com/fhswf/descraibe/commit/2361ace7b4b7572ec9dc3e847fdaa93324b3ad39))
* **config:** replace presets with full environments structure from notebook gpt_config.yaml ([cfba03c](https://github.com/fhswf/descraibe/commit/cfba03cec73bac53fa2ad4b8887655d2e091eb90))
* correct formatting of OPENAI_API_KEY in openai-sealedsecret.yaml ([68bdcaf](https://github.com/fhswf/descraibe/commit/68bdcaf69bf9ce6fda292b1021bc58ccdcbb6cd4))
* correct name of image column in data frame ([5bf0671](https://github.com/fhswf/descraibe/commit/5bf067167a47b4943cb830629f83f2c5a17ab173))
* Correct package.json path in Vite config. ([e9ee84a](https://github.com/fhswf/descraibe/commit/e9ee84a196f09f6f2923681060937c4ee758765d))
* **docs:** update README and SealedSecret manifest for OpenAI API key handling ([21d348f](https://github.com/fhswf/descraibe/commit/21d348fef5ad34e34e017be16d5107e36565f1c4))
* downgrade eslint to resolve compatibility issue in build ([0759bc6](https://github.com/fhswf/descraibe/commit/0759bc6f9348dd16c914ee17f1db64af51ab729f))
* german error message and hint text in StepGenerate (Schritt 5) ([cda6db9](https://github.com/fhswf/descraibe/commit/cda6db911a0626fb4915b824e697cb95bd50b78e))
* Import `useMemo` in `useJob` hook. ([f376291](https://github.com/fhswf/descraibe/commit/f37629181f17d42f8da95ec81c5dd98bc982ed03))
* **k8s:** correct indentation in openai-sealedsecret.yaml template section ([6c46474](https://github.com/fhswf/descraibe/commit/6c46474ccaa289a01adb14aa837d143cb4d1bd55))
* **k8s:** revert webapp image tag to v0.20.0 ([2616fbe](https://github.com/fhswf/descraibe/commit/2616fbeef12d063d44778dafdac1d5f83f8ad1fa))
* **k8s:** update Ingress host value for staging environment ([6e45fcc](https://github.com/fhswf/descraibe/commit/6e45fcce01cc8ec3fe04b2efd1b202a1b10a3963))
* **k8s:** update OPENAI_API_KEY in SealedSecret for staging environment ([72e0f8b](https://github.com/fhswf/descraibe/commit/72e0f8b84a97d2a4acddc872c24e955cebc7dc76))
* minor fixes in useJob hook ([c1ea265](https://github.com/fhswf/descraibe/commit/c1ea265a640a3eb7afb8a2d896a5457061e20ef4))
* minor prompt template formatting adjustments. ([acfd245](https://github.com/fhswf/descraibe/commit/acfd245cec8bdc989b50e7c8a9c9e2a7f365972e))
* minor prompt template formatting adjustments. ([c8ea022](https://github.com/fhswf/descraibe/commit/c8ea022e45ecbbb5747d6b0f55b08accc6311e1c))
* only rebuild Docker image when webapp files change ([c2ee68f](https://github.com/fhswf/descraibe/commit/c2ee68f8293adbf01fcc572fc269c48ed2bb5b09))
* parsing presets ([2191f73](https://github.com/fhswf/descraibe/commit/2191f73c8676913ac58eccbf29bb4ea28822550b))
* parsing presets ([b3d183f](https://github.com/fhswf/descraibe/commit/b3d183f41b7382e3bbc8f69b41e456e6341f3afa))
* prevent release build cancellation by concurrency group conflict ([81b4fb2](https://github.com/fhswf/descraibe/commit/81b4fb24fb9ceadad23ce8fdb068d081a5949594))
* read gptParams from window on mount to fix race condition in StepGenerate ([9cc05a6](https://github.com/fhswf/descraibe/commit/9cc05a6a754f2ed4c196300d9f591462fd7203b8))
* read prompts from config files ([5bf0671](https://github.com/fhswf/descraibe/commit/5bf067167a47b4943cb830629f83f2c5a17ab173))
* Refactor progress bar callback to trigger on `attr == 'index'`, safely retrieve total, and include error handling. ([94989bb](https://github.com/fhswf/descraibe/commit/94989bb437f5832edfb01784c197819f61958794))
* remove unnecessary line breaks in OPENAI_API_KEY in openai-sealedsecret.yaml ([6719c8a](https://github.com/fhswf/descraibe/commit/6719c8a415077b31189110e1e47ae2f52f200076))
* trigger new release ([da559d5](https://github.com/fhswf/descraibe/commit/da559d5ac767fb4471375417f33a19a670c2fd1c))
* trigger workflow ([a8d4845](https://github.com/fhswf/descraibe/commit/a8d4845cd08c3a20b8c2646da1886423cc3e40ae))
* Update ArgoCD application source repository URL and path to `fhswf` organization and `webapp/k8s` respectively. ([0b08825](https://github.com/fhswf/descraibe/commit/0b088253bf3d041954da30db54e55bb26a84d350))
* update container image name to use repository instead of repository_owner ([e65f9bf](https://github.com/fhswf/descraibe/commit/e65f9bff5bee1772ae8267fb6dd1e7633e83b3e5))
* update CSV writer to use comma delimiter and adjust frame time format to dot ([25e3144](https://github.com/fhswf/descraibe/commit/25e31447b4fa0c8eaa4152fda941f1d28d15f8ba))
* update Frazier CSV writer to use semicolon delimiter and remove duration field ([89e695d](https://github.com/fhswf/descraibe/commit/89e695d643e2608ed9f90f4e144b2eba5e666d7e))
* Update job metadata handling to include original video filename ([e740f72](https://github.com/fhswf/descraibe/commit/e740f72a9b1f79634e8fd950c11b08ce939a8be0))
* Update Kustomize configuration. ([ca65644](https://github.com/fhswf/descraibe/commit/ca65644cadcd40144ad56db61b15018321e62482))
* Update webapp Dockerfile. ([297fb0c](https://github.com/fhswf/descraibe/commit/297fb0c13af2a91d1646fee664c36f30dfda1be8))
* use nvidia/cuda base image instead of cudnn8-runtime to reduce size ([fdb27cf](https://github.com/fhswf/descraibe/commit/fdb27cfecf4ebc74eafad3cc087de0fa81b26116))


### Documentation

* **notebooks:** add data pipeline README ([76341ab](https://github.com/fhswf/descraibe/commit/76341ab14a5adbc474452a3ca2fdb50ee367e68e))
* **readme:** update project structure and description ([fbc1ed0](https://github.com/fhswf/descraibe/commit/fbc1ed083544f8be3d26f74b4983438d4815f7d8))

## [0.22.3](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.22.2...v0.22.3) (2026-05-07)


### Bug Fixes

* update Frazier CSV writer to use semicolon delimiter and remove duration field ([89e695d](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/89e695d643e2608ed9f90f4e144b2eba5e666d7e))

## [0.22.2](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.22.1...v0.22.2) (2026-05-07)


### Bug Fixes

* trigger new release ([da559d5](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/da559d5ac767fb4471375417f33a19a670c2fd1c))

## [0.22.1](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.22.0...v0.22.1) (2026-05-07)


### Bug Fixes

* update CSV writer to use comma delimiter and adjust frame time format to dot ([25e3144](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/25e31447b4fa0c8eaa4152fda941f1d28d15f8ba))

## [0.22.0](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.21.0...v0.22.0) (2026-05-06)


### Features

* Add scene detection progress reporting and frame count functionality ([bab6606](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/bab6606731e2650e7fd5a28be0c42f2178b69801))
* Add transcript context handling and previous AD context to GPT description ([df13084](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/df130845f7d5933b8eba0cf386945dd06b5cee14))
* Display storage quota information in the frontend ([e740f72](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/e740f72a9b1f79634e8fd950c11b08ce939a8be0))
* Enhance audio extraction process in VAD pipeline ([e740f72](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/e740f72a9b1f79634e8fd950c11b08ce939a8be0))
* Enhance error handling and text management in GPT processing and SRT widget ([90dbcae](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/90dbcae6190605b93cced62ffa15ecd92dc3f478))
* enhance transcription process with progress tracking and job status updates ([188f054](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/188f054705a4b355d2623ad423e51fefecc3a85a))
* Enhance video handling by introducing displayedVideo state and updating VideoTimeline to use timelineJobData ([8219146](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/82191462aef2c79e6b1e5671bd6b5e658b029827))
* Extend session manager to include original video filename and SHA256 ([e740f72](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/e740f72a9b1f79634e8fd950c11b08ce939a8be0))
* implement chunked video upload functionality and enhance progress tracking ([d54c198](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/d54c19810a5f495798439028abb68fa9d3bbc152))
* Implement consecutive error handling in GPT generation and add corresponding tests ([bbb23dd](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/bbb23dd7813f2a4f01303ed58f485e1fd6824e87))
* Implement in-process event bus for pub/sub with event replay ([e740f72](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/e740f72a9b1f79634e8fd950c11b08ce939a8be0))
* implement job summary streaming and enhance upload progress tracking ([be89cf7](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/be89cf78ee5fc9fbff817e69d245cd672275639e))
* implement video caching mechanism and enhance progress tracking in image extraction ([501372b](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/501372b20fd4ea667856cf9c8a382880637b7810))
* Improve model selection handling in ConfigModal and JobProvider ([b183f6c](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/b183f6caa3e026bbaf478a55aa03dab831a33e89))
* Introduce environment variables for frontend build configuration ([e740f72](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/e740f72a9b1f79634e8fd950c11b08ce939a8be0))
* **k8s:** add SealedSecrets for OpenAI API keys in staging and release environments ([69e8fde](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/69e8fde17b525c9727553131091ea083bd09cd5f))
* **k8s:** restructure deployment configuration for staging and release environments ([8f82711](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/8f8271111a82c6e91672eb1dd2b5591dc5bd3bff))
* Refactor VideoTimeline to improve state management and enhance audio region handling ([e403121](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/e403121185e1ae7b73d19810a9019ce58ca1196f))
* Strip whitespace from API key in TTS generation and add corresponding test ([f765fec](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/f765feca0ca72830154a8769c2837a0b28c82a11))
* Update GPT model references to gpt-5-mini-2025-08-07 and improve model selection handling ([f3d72ef](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/f3d72ef3bda88fa81ec367073cc027864386f209))


### Bug Fixes

* **docs:** update README and SealedSecret manifest for OpenAI API key handling ([21d348f](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/21d348fef5ad34e34e017be16d5107e36565f1c4))
* **k8s:** correct indentation in openai-sealedsecret.yaml template section ([6c46474](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/6c46474ccaa289a01adb14aa837d143cb4d1bd55))
* **k8s:** revert webapp image tag to v0.20.0 ([2616fbe](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/2616fbeef12d063d44778dafdac1d5f83f8ad1fa))
* **k8s:** update Ingress host value for staging environment ([6e45fcc](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/6e45fcce01cc8ec3fe04b2efd1b202a1b10a3963))
* **k8s:** update OPENAI_API_KEY in SealedSecret for staging environment ([72e0f8b](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/72e0f8b84a97d2a4acddc872c24e955cebc7dc76))
* Update job metadata handling to include original video filename ([e740f72](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/e740f72a9b1f79634e8fd950c11b08ce939a8be0))

## [0.21.0](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.20.0...v0.21.0) (2026-03-17)


### Features

* Add `store=True` to `llm.generate` calls to enable response storage. ([fcefe7c](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/fcefe7c6e0d093dd4dffb8b5858a3fc6f53ce44f))
* Add configurable syllables per second parameter to the UI and update its default value to 6.0 across the application. ([b25fa9e](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/b25fa9e7518df98d25136ce99d6f6d6e0c076f46))
* implement per-job logging to a dedicated file and expose it via API. ([58c8434](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/58c8434cf1e197dd2b0ef66225331316cfe3970d))

## [0.20.0](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.19.1...v0.20.0) (2026-03-13)


### Features

* add _load_available_models() and extend /api/system_info endpoint ([c32e5c7](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/c32e5c790b38216ebaad3b4bc20a38908a044b6e))
* Add ArgoCD annotations for GitHub deployment notifications and an external link. ([16866af](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/16866af86d98b24614b869493b04b10f9c3fd969))
* Add disk fallback to `get_job` to load jobs from disk if not found in memory. ([31e591c](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/31e591cd3f4d3e018a47a79d9532ff6d81288059))
* Add GitHub deployment creation for releases and remove ArgoCD deployment notification subscription. ([d2c8961](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/d2c896185528971b8d5c83108b2df3bce0bb1e6f))
* Add Kubernetes deployment configurations and enhance image extraction with timestamp handling, blur detection, and refined frame selection. ([2a915a8](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/2a915a8ac7fc6dd4f9632fb148edc7ef9344e1c6))
* Add TTS generation and final video export functionality, including a new backend pipeline and frontend step. ([dcb5a26](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/dcb5a26806b89f4b767ea3a9107544140c3179f6))
* add webapp for the AD process ([9def641](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/9def641f881646b6e6e6810a653fc23104f71564))
* centralize progress display into a new `GlobalProgress` component and refactor step components to use global progress state. ([0283003](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/0283003f203188e0f9d25ddbd44160d4d3134346))
* Configure Playwright to automatically start the Flask backend and update `package.json` test scripts and module type. ([68b761f](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/68b761f5dd659399dcfe0c031686a3cd20a24736))
* Display application version in the UI and update package versions. ([82460dd](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/82460ddfd2284769759dd8d8fe2b6f780c1cab31))
* editing of ad slots ([4eda520](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/4eda52010753b6c3f266ad7169754aaafa5a2147))
* enhance error handling in UI ([5bf0671](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/5bf067167a47b4943cb830629f83f2c5a17ab173))
* enhance video timeline UI with updated Wavesurfer styles, improved AD slot appearance, and interactive image thumbnails. ([ad6fac2](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/ad6fac25cca106412e7254c943d6d6e2fe5f758c))
* Implement asynchronous slot generation with progress tracking and dedicated UI updates. ([dfbfdcd](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/dfbfdcda58e4c7881bb1b41cec70ee8c5cf962e2))
* Implement auto-loading of GPT prompts from a mounted directory, configured via Kubernetes ConfigMap. ([1747dc6](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/1747dc6187932a9bf6402b1bc7ad6c24b7620c8d))
* Implement detailed progress reporting for audio extraction and transcription, including UI updates. ([7ef9f97](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/7ef9f97abebac0f9745eb671ea339d35579380ce))
* Implement GPU detection and utilization for transcription, displaying the status in the frontend UI. ([740635a](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/740635acc68a4d54c95ec19cd3fc0a0817a06d91))
* Implement job state persistence to disk, add ArgoCD deployment manifests, and include new tests for session management and VAD. ([bbd58e2](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/bbd58e2bbb726cb285f49c2559963e3ca81bb6bb))
* Implement model-specific parameters for temperature, max tokens, and detail, including fixed temperature for reasoning models. ([b728d2a](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/b728d2ac87ff2547bf32dcb65112c3808430aeb7))
* Implement resumable chunked file uploads with dedicated backend endpoints for initialization, status, and chunk handling. ([15bbe0a](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/15bbe0add464af41cf6e1ffbc2e9bfc17b15907c))
* Implement session restoration and reset in the frontend, and update VAD audio loading to use soundfile. ([f9223bd](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/f9223bde193b8090a8a0c1c835b90820fc6fcc04))
* implement uv-based dependency locking. ([4527471](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/45274717bee6d497b13ecc96d98c0c6624592962))
* Improve video timeline image visibility by increasing component heights. ([760ef5a](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/760ef5a1ce5a9d36dc9bcdf9408fe688369e52f7))
* introduce a new configuration modal to manage pipeline parameters and models for all steps, replacing the old prompts step. ([a809f50](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/a809f50d069b53ef03411308e43cdb95161d53a1))
* Introduce a new React/Vite frontend application featuring a multi-step UI for audiodescription job management, and update backend integration. ([2f83799](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/2f8379905edf5d1f2a1518c314872fe5da4dc29e))
* Migrate Ingress configuration from Nginx to Traefik and update the host domain. ([88c84f2](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/88c84f2875dc4949bf0f02e3608bbbc7d6aaca82))
* migrate the webapp backend from Flask to FastAPI and update associated dependencies. ([#60](https://github.com/fhswf/Audiodeskriptionen_SS25/issues/60)) ([5bf0671](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/5bf067167a47b4943cb830629f83f2c5a17ab173))
* Replaced the custom AD audio strip UI with interactive WaveSurfer regions for audio descriptions, including playback controls, and refined image path parsing. ([a28f2f3](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/a28f2f30e18c0a6d2b2faf7e229a17f7b5fea861))
* Standardize time display with optional hours, enhance video timeline controls and interaction, and refactor the main application layout. ([8436ea8](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/8436ea8412d64eea193a26c00a2d03553a5393ac))
* Update favicon and app logo, add custom scrollbar styling, and refactor Wavesurfer timeline integration. ([d0d7589](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/d0d7589e79cf25a30decb31761af3175ed3258ff))
* Update PVC to use ReadWriteMany access mode and ceph-filesystem storage class. ([e34de27](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/e34de27060507006c3fb4ae10476eb69424a8695))


### Bug Fixes

* Adjust image preview styling and hover behavior in VideoTimeline to prevent overflow issues and refine positioning. ([1ca6d8e](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/1ca6d8ef8dadcad47d0fb2bafd76dd8006471e41))
* Change CSV export time format from milliseconds to frames using a new `_frame_time` function. ([407b6e4](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/407b6e4af45c2fdbae3d291a0dba92341c48d8bd)), closes [#91](https://github.com/fhswf/Audiodeskriptionen_SS25/issues/91)
* **ci:** correct release-please component file paths to avoid double webapp/ prefix ([61a8e69](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/61a8e6983b390fb06e8ff9f5bcfce419381a88d7))
* **ci:** move k8s and CHANGELOG into webapp directory for release-please tracking ([d9a27f6](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/d9a27f6de0461a1355b0d6f883c4ace2c11df85c))
* **ci:** revert updating deployment.yaml ([4527471](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/45274717bee6d497b13ecc96d98c0c6624592962))
* **config:** replace presets with full environments structure from notebook gpt_config.yaml ([2361ace](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/2361ace7b4b7572ec9dc3e847fdaa93324b3ad39))
* **config:** replace presets with full environments structure from notebook gpt_config.yaml ([cfba03c](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/cfba03cec73bac53fa2ad4b8887655d2e091eb90))
* correct name of image column in data frame ([5bf0671](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/5bf067167a47b4943cb830629f83f2c5a17ab173))
* Correct package.json path in Vite config. ([e9ee84a](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/e9ee84a196f09f6f2923681060937c4ee758765d))
* downgrade eslint to resolve compatibility issue in build ([0759bc6](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/0759bc6f9348dd16c914ee17f1db64af51ab729f))
* german error message and hint text in StepGenerate (Schritt 5) ([cda6db9](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/cda6db911a0626fb4915b824e697cb95bd50b78e))
* Import `useMemo` in `useJob` hook. ([f376291](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/f37629181f17d42f8da95ec81c5dd98bc982ed03))
* minor fixes in useJob hook ([c1ea265](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/c1ea265a640a3eb7afb8a2d896a5457061e20ef4))
* minor prompt template formatting adjustments. ([acfd245](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/acfd245cec8bdc989b50e7c8a9c9e2a7f365972e))
* minor prompt template formatting adjustments. ([c8ea022](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/c8ea022e45ecbbb5747d6b0f55b08accc6311e1c))
* parsing presets ([2191f73](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/2191f73c8676913ac58eccbf29bb4ea28822550b))
* parsing presets ([b3d183f](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/b3d183f41b7382e3bbc8f69b41e456e6341f3afa))
* read gptParams from window on mount to fix race condition in StepGenerate ([9cc05a6](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/9cc05a6a754f2ed4c196300d9f591462fd7203b8))
* read prompts from config files ([5bf0671](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/5bf067167a47b4943cb830629f83f2c5a17ab173))
* Refactor progress bar callback to trigger on `attr == 'index'`, safely retrieve total, and include error handling. ([94989bb](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/94989bb437f5832edfb01784c197819f61958794))
* trigger workflow ([a8d4845](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/a8d4845cd08c3a20b8c2646da1886423cc3e40ae))
* Update ArgoCD application source repository URL and path to `fhswf` organization and `webapp/k8s` respectively. ([0b08825](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/0b088253bf3d041954da30db54e55bb26a84d350))
* Update Kustomize configuration. ([ca65644](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/ca65644cadcd40144ad56db61b15018321e62482))
* Update webapp Dockerfile. ([297fb0c](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/297fb0c13af2a91d1646fee664c36f30dfda1be8))
* use nvidia/cuda base image instead of cudnn8-runtime to reduce size ([fdb27cf](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/fdb27cfecf4ebc74eafad3cc087de0fa81b26116))

## [0.19.1](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.19.0...v0.19.1) (2026-03-13)


### Bug Fixes

* Change CSV export time format from milliseconds to frames using a new `_frame_time` function. ([407b6e4](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/407b6e4af45c2fdbae3d291a0dba92341c48d8bd)), closes [#91](https://github.com/fhswf/Audiodeskriptionen_SS25/issues/91)

## [0.19.0](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.18.0...v0.19.0) (2026-03-12)


### Features

* Replaced the custom AD audio strip UI with interactive WaveSurfer regions for audio descriptions, including playback controls, and refined image path parsing. ([a28f2f3](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/a28f2f30e18c0a6d2b2faf7e229a17f7b5fea861))


### Bug Fixes

* use nvidia/cuda base image instead of cudnn8-runtime to reduce size ([fdb27cf](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/fdb27cfecf4ebc74eafad3cc087de0fa81b26116))

## [0.18.0](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.17.1...v0.18.0) (2026-03-12)


### Features

* introduce a new configuration modal to manage pipeline parameters and models for all steps, replacing the old prompts step. ([a809f50](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/a809f50d069b53ef03411308e43cdb95161d53a1))

## [0.17.1](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.17.0...v0.17.1) (2026-03-12)


### Bug Fixes

* Adjust image preview styling and hover behavior in VideoTimeline to prevent overflow issues and refine positioning. ([1ca6d8e](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/1ca6d8ef8dadcad47d0fb2bafd76dd8006471e41))

## [0.17.0](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.16.1...v0.17.0) (2026-03-12)


### Features

* Add GitHub deployment creation for releases and remove ArgoCD deployment notification subscription. ([d2c8961](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/d2c896185528971b8d5c83108b2df3bce0bb1e6f))
* enhance video timeline UI with updated Wavesurfer styles, improved AD slot appearance, and interactive image thumbnails. ([ad6fac2](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/ad6fac25cca106412e7254c943d6d6e2fe5f758c))

## [0.16.1](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.16.0...v0.16.1) (2026-03-12)


### Bug Fixes

* Correct package.json path in Vite config. ([e9ee84a](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/e9ee84a196f09f6f2923681060937c4ee758765d))

## [0.16.0](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.15.0...v0.16.0) (2026-03-12)


### Features

* Display application version in the UI and update package versions. ([82460dd](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/82460ddfd2284769759dd8d8fe2b6f780c1cab31))
* Improve video timeline image visibility by increasing component heights. ([760ef5a](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/760ef5a1ce5a9d36dc9bcdf9408fe688369e52f7))

## [0.15.0](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.14.1...v0.15.0) (2026-03-12)


### Features

* Implement model-specific parameters for temperature, max tokens, and detail, including fixed temperature for reasoning models. ([b728d2a](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/b728d2ac87ff2547bf32dcb65112c3808430aeb7))


### Bug Fixes

* Update Kustomize configuration. ([ca65644](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/ca65644cadcd40144ad56db61b15018321e62482))

## [0.14.1](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.14.0...v0.14.1) (2026-03-11)


### Bug Fixes

* parsing presets ([2191f73](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/2191f73c8676913ac58eccbf29bb4ea28822550b))
* parsing presets ([b3d183f](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/b3d183f41b7382e3bbc8f69b41e456e6341f3afa))

## [0.14.0](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.13.1...v0.14.0) (2026-03-10)


### Features

* implement uv-based dependency locking. ([4527471](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/45274717bee6d497b13ecc96d98c0c6624592962))


### Bug Fixes

* **ci:** revert updating deployment.yaml ([4527471](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/45274717bee6d497b13ecc96d98c0c6624592962))

## [0.13.1](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.13.0...v0.13.1) (2026-03-10)


### Bug Fixes

* minor fixes in useJob hook ([c1ea265](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/c1ea265a640a3eb7afb8a2d896a5457061e20ef4))

## [0.13.0](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.12.2...v0.13.0) (2026-03-10)


### Features

* add _load_available_models() and extend /api/system_info endpoint ([c32e5c7](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/c32e5c790b38216ebaad3b4bc20a38908a044b6e))


### Bug Fixes

* **config:** replace presets with full environments structure from notebook gpt_config.yaml ([2361ace](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/2361ace7b4b7572ec9dc3e847fdaa93324b3ad39))
* **config:** replace presets with full environments structure from notebook gpt_config.yaml ([cfba03c](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/cfba03cec73bac53fa2ad4b8887655d2e091eb90))
* german error message and hint text in StepGenerate (Schritt 5) ([cda6db9](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/cda6db911a0626fb4915b824e697cb95bd50b78e))
* minor prompt template formatting adjustments. ([acfd245](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/acfd245cec8bdc989b50e7c8a9c9e2a7f365972e))
* minor prompt template formatting adjustments. ([c8ea022](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/c8ea022e45ecbbb5747d6b0f55b08accc6311e1c))

## [0.12.2](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.12.1...v0.12.2) (2026-03-09)


### Bug Fixes

* read gptParams from window on mount to fix race condition in StepGenerate ([9cc05a6](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/9cc05a6a754f2ed4c196300d9f591462fd7203b8))

## [0.12.1](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.12.0...v0.12.1) (2026-02-24)


### Bug Fixes

* Refactor progress bar callback to trigger on `attr == 'index'`, safely retrieve total, and include error handling. ([94989bb](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/94989bb437f5832edfb01784c197819f61958794))

## [0.12.0](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.11.0...v0.12.0) (2026-02-24)


### Features

* Update favicon and app logo, add custom scrollbar styling, and refactor Wavesurfer timeline integration. ([d0d7589](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/d0d7589e79cf25a30decb31761af3175ed3258ff))

## [0.11.0](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.10.1...v0.11.0) (2026-02-24)


### Features

* Add disk fallback to `get_job` to load jobs from disk if not found in memory. ([31e591c](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/31e591cd3f4d3e018a47a79d9532ff6d81288059))
* Add TTS generation and final video export functionality, including a new backend pipeline and frontend step. ([dcb5a26](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/dcb5a26806b89f4b767ea3a9107544140c3179f6))
* centralize progress display into a new `GlobalProgress` component and refactor step components to use global progress state. ([0283003](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/0283003f203188e0f9d25ddbd44160d4d3134346))

## [0.10.1](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.10.0...v0.10.1) (2026-02-24)


### Bug Fixes

* downgrade eslint to resolve compatibility issue in build ([0759bc6](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/0759bc6f9348dd16c914ee17f1db64af51ab729f))

## [0.10.0](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.9.0...v0.10.0) (2026-02-24)


### Features

* editing of ad slots ([4eda520](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/4eda52010753b6c3f266ad7169754aaafa5a2147))

## [0.9.0](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.8.1...v0.9.0) (2026-02-24)


### Features

* Introduce a new React/Vite frontend application featuring a multi-step UI for audiodescription job management, and update backend integration. ([2f83799](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/2f8379905edf5d1f2a1518c314872fe5da4dc29e))
* Standardize time display with optional hours, enhance video timeline controls and interaction, and refactor the main application layout. ([8436ea8](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/8436ea8412d64eea193a26c00a2d03553a5393ac))

## [0.8.1](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.8.0...v0.8.1) (2026-02-23)


### Bug Fixes

* Update webapp Dockerfile. ([297fb0c](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/297fb0c13af2a91d1646fee664c36f30dfda1be8))

## [0.8.0](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.7.0...v0.8.0) (2026-02-23)


### Features

* enhance error handling in UI ([5bf0671](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/5bf067167a47b4943cb830629f83f2c5a17ab173))
* migrate the webapp backend from Flask to FastAPI and update associated dependencies. ([#60](https://github.com/fhswf/Audiodeskriptionen_SS25/issues/60)) ([5bf0671](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/5bf067167a47b4943cb830629f83f2c5a17ab173))


### Bug Fixes

* correct name of image column in data frame ([5bf0671](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/5bf067167a47b4943cb830629f83f2c5a17ab173))
* read prompts from config files ([5bf0671](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/5bf067167a47b4943cb830629f83f2c5a17ab173))

## [0.7.0](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.6.1...v0.7.0) (2026-02-23)


### Features

* Implement detailed progress reporting for audio extraction and transcription, including UI updates. ([7ef9f97](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/7ef9f97abebac0f9745eb671ea339d35579380ce))
* Implement GPU detection and utilization for transcription, displaying the status in the frontend UI. ([740635a](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/740635acc68a4d54c95ec19cd3fc0a0817a06d91))

## [0.6.1](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.6.0...v0.6.1) (2026-02-23)


### Bug Fixes

* trigger workflow ([a8d4845](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/a8d4845cd08c3a20b8c2646da1886423cc3e40ae))

## [0.6.0](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.5.0...v0.6.0) (2026-02-23)


### Features

* Implement resumable chunked file uploads with dedicated backend endpoints for initialization, status, and chunk handling. ([15bbe0a](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/15bbe0add464af41cf6e1ffbc2e9bfc17b15907c))
* Update PVC to use ReadWriteMany access mode and ceph-filesystem storage class. ([e34de27](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/e34de27060507006c3fb4ae10476eb69424a8695))

## [0.5.0](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.4.0...v0.5.0) (2026-02-23)


### Features

* Add ArgoCD annotations for GitHub deployment notifications and an external link. ([16866af](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/16866af86d98b24614b869493b04b10f9c3fd969))

## [0.4.0](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.3.0...v0.4.0) (2026-02-23)


### Features

* Implement asynchronous slot generation with progress tracking and dedicated UI updates. ([dfbfdcd](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/dfbfdcda58e4c7881bb1b41cec70ee8c5cf962e2))

## [0.3.0](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.2.1...v0.3.0) (2026-02-23)


### Features

* Migrate Ingress configuration from Nginx to Traefik and update the host domain. ([88c84f2](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/88c84f2875dc4949bf0f02e3608bbbc7d6aaca82))


### Bug Fixes

* **ci:** correct release-please component file paths to avoid double webapp/ prefix ([61a8e69](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/61a8e6983b390fb06e8ff9f5bcfce419381a88d7))

## [0.2.1](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.2.0...v0.2.1) (2026-02-23)


### Bug Fixes

* **ci:** move k8s and CHANGELOG into webapp directory for release-please tracking ([d9a27f6](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/d9a27f6de0461a1355b0d6f883c4ace2c11df85c))
* Update ArgoCD application source repository URL and path to `fhswf` organization and `webapp/k8s` respectively. ([0b08825](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/0b088253bf3d041954da30db54e55bb26a84d350))

## [0.2.0](https://github.com/fhswf/Audiodeskriptionen_SS25/compare/v0.1.0...v0.2.0) (2026-02-23)


### Features

* Add Kubernetes deployment configurations and enhance image extraction with timestamp handling, blur detection, and refined frame selection. ([2a915a8](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/2a915a8ac7fc6dd4f9632fb148edc7ef9344e1c6))
* add webapp for the AD process ([9def641](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/9def641f881646b6e6e6810a653fc23104f71564))
* Configure Playwright to automatically start the Flask backend and update `package.json` test scripts and module type. ([68b761f](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/68b761f5dd659399dcfe0c031686a3cd20a24736))
* Implement auto-loading of GPT prompts from a mounted directory, configured via Kubernetes ConfigMap. ([1747dc6](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/1747dc6187932a9bf6402b1bc7ad6c24b7620c8d))
* Implement job state persistence to disk, add ArgoCD deployment manifests, and include new tests for session management and VAD. ([bbd58e2](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/bbd58e2bbb726cb285f49c2559963e3ca81bb6bb))
* Implement session restoration and reset in the frontend, and update VAD audio loading to use soundfile. ([f9223bd](https://github.com/fhswf/Audiodeskriptionen_SS25/commit/f9223bde193b8090a8a0c1c835b90820fc6fcc04))
