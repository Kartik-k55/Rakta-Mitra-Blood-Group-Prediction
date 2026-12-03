import glob, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'code', 'vgg16_svm'))
from PIL import Image
from scanners.normalizer import normalize_fingerprint_image
from app import load_hybrid_vgg16_svm_model, VGG16_KERAS_MODEL_PATH, CLASSES
from ridge_patterns import extract_ridge_domain_feature_vector, compute_dermatoglyphic_prior_scores
from vgg16_extractor import preprocess_image_for_vgg16
import tensorflow as tf
import numpy as np

pipeline = load_hybrid_vgg16_svm_model()
vgg16_keras = tf.keras.models.load_model(VGG16_KERAS_MODEL_PATH, compile=False)
gap_layer = vgg16_keras.get_layer('deep_gap_embeddings')
vgg16_feat_ext = tf.keras.Model(inputs=vgg16_keras.input, outputs=gap_layer.output)

scaler = pipeline['scaler']
pca = pipeline['pca']
svm = pipeline['svm']
calibrator = pipeline.get('calibrator')

print('Testing Raw vs Calibrated on all 8 classes:')
for bg in CLASSES:
    paths = glob.glob(f'dataset/dataset_blood_group/{bg}/*.BMP')
    if paths:
        img = Image.open(paths[0])
        norm_img, _, _, _ = normalize_fingerprint_image(img)
        ridge_vec, best_p, p_probs, _ = extract_ridge_domain_feature_vector(norm_img)
        vgg_in = preprocess_image_for_vgg16(norm_img)
        deep_vec = vgg16_feat_ext.predict(np.expand_dims(vgg_in, axis=0), verbose=0)[0]
        hybrid_vec = np.hstack([deep_vec, ridge_vec])
        pca_vec = pca.transform(scaler.transform([hybrid_vec]))
        raw_probs = svm.predict_proba(pca_vec)[0]
        raw_top = CLASSES[np.argmax(raw_probs)]
        raw_conf = raw_probs[np.argmax(raw_probs)] * 100
        
        prior_dict = compute_dermatoglyphic_prior_scores(p_probs)
        cal_probs = calibrator.calibrate_probabilities(raw_probs.reshape(1, -1), [prior_dict])[0]
        cal_top = CLASSES[np.argmax(cal_probs)]
        cal_conf = cal_probs[np.argmax(cal_probs)] * 100
        print(f'Actual: {bg:<4} | RAW SVM: {raw_top:<4} ({raw_conf:.1f}%) | CALIBRATED: {cal_top:<4} ({cal_conf:.1f}%)')
