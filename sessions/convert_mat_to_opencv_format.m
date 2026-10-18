% 1. Select the MATLAB calibration file
[matFile, matFolder] = uigetfile('*.mat', ...
    'Select camera calibration MAT file');

if isequal(matFile, 0)
    return;
end

S = load(fullfile(matFolder, matFile));

assert(isfield(S, 'cameraParams'), ...
    'Selected MAT file does not contain cameraParams.');

cameraParams = S.cameraParams;

% 2. Convert to OpenCV conventions
% Handles matrix layout and MATLAB-to-OpenCV pixel-origin conversion.
[K, distCoeffs] = cameraIntrinsicsToOpenCV(cameraParams);

% 3. Build JSON data
[~, cameraName] = fileparts(matFile);

calib = struct();
calib.camera = cameraName;
calib.camera_matrix = K;
calib.distortion_coefficients = reshape(distCoeffs, 1, []);
calib.distortion_model = 'plumb_bob';

% MATLAB ImageSize is [height, width].
% This JSON uses [width, height].
calib.img_size = [cameraParams.ImageSize(2), ...
    cameraParams.ImageSize(1)];

calib.avg_reprojection_error = cameraParams.MeanReprojectionError;

% 4. Choose output filename
[jsonFile, jsonFolder] = uiputfile('*.json', ...
    'Save OpenCV calibration JSON', ...
    fullfile(matFolder, [cameraName '.json']));

if isequal(jsonFile, 0)
    return;
end

% 5. Write JSON
outputPath = fullfile(jsonFolder, jsonFile);
jsonText = jsonencode(calib, 'PrettyPrint', true);

fid = fopen(outputPath, 'w');
assert(fid ~= -1, 'Cannot open output file: %s', outputPath);

try
    fprintf(fid, '%s\n', jsonText);
catch ME
    fclose(fid);
    rethrow(ME);
end
fclose(fid);

fprintf('Calibration exported to:\n%s\n', outputPath);
disp(calib);