import glob, os
from PIL import Image
from scanners.normalizer import normalize_fingerprint_image
from app import run_hybrid_vgg16_svm_inference, run_hybrid_resnet_svm_inference, run_ensemble_inference, CLASSES

print('Testing samples from all 8 blood groups...')
for bg in CLASSES:
    paths = glob.glob(f'dataset/dataset_blood_group/{bg}/*.BMP')
    if not paths:
        paths = glob.glob(f'dataset/*/{bg}/*.BMP')
    if paths:
        img_p = paths[0]
        img = Image.open(img_p)
        norm_img, _, _, _ = normalize_fingerprint_image(img)
        vgg_pred = run_hybrid_vgg16_svm_inference(norm_img)
        res_pred = run_hybrid_resnet_svm_inference(norm_img)
        ens_pred = run_ensemble_inference(norm_img)
        print(f"Actual: {bg:<4} | VGG16-SVM: {vgg_pred['prediction']} ({vgg_pred['confidence']}%) | ResNet-SVM: {res_pred['prediction']} ({res_pred['confidence']}%) | Ensemble: {ens_pred['prediction']} ({ens_pred['confidence']}%)")
    else:
        print(f"Actual: {bg:<4} | No samples found")
