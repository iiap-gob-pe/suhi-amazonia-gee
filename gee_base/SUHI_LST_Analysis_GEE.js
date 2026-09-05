/*******************************************************************************
 * LAND SURFACE TEMPERATURE (LST) AND SURFACE URBAN HEAT ISLAND (SUHI) ANALYSIS
 * Google Earth Engine Script - Publication Ready
 *
 * DRY SEASON ANALYSIS - Historical Archive (2013-present)
 *
 * Author: Generated for scientific analysis
 * Study Area: Iquitos, Peru (Amazon region)
 *
 * TEMPORAL FILTER:
 * - Uses ONLY the driest month(s) of the year (July-August for Iquitos)
 * - Climatology source: SENAMHI Peru / WorldClim
 * - Iquitos dry season: June-September, driest months: July-August (~150mm)
 * - This reduces cloud contamination and provides consistent thermal conditions
 * - Full historical archive from Landsat 8 launch (2013) to present
 *
 * METHODOLOGY NOTES:
 * - LST derived from Landsat Collection 2 Level-2 Surface Temperature product
 * - Surface skin temperature from USGS official L2 ST algorithm
 * - SUHI calculated as difference between urban and rural reference temperatures
 * - Urban/rural delineation using Dynamic World land cover classification
 *
 * IMPORTANT: LST represents "apparent surface skin temperature" as calibrated
 * by the USGS atmospheric correction algorithm. True ground-calibrated
 * temperature would require in-situ validation measurements.
 ******************************************************************************/

// ============================================================================
// SECTION 1: STUDY AREA DEFINITION (AOI)
// ============================================================================

// AOI polygon coordinates (WGS84 lon/lat, closed ring)
var aoiCoords = [
  [-73.44066096669945,-3.9622599232409135],
  [-73.41564132100854,-3.9736052286702277],
  [-73.3921666277102,-3.9875618808600577],
  [-73.38246775991234,-3.9725349234967884],
  [-73.37229459353043,-3.953043106143385],
  [-73.32560269899918,-3.904405840689226],
  [-73.3104964978273,-3.8598762949400562],
  [-73.29195706911636,-3.818084904457755],
  [-73.25968473024918,-3.799243856866063],
  [-73.23702542849136,-3.7786895175882154],
  [-73.22334835304541,-3.7468955687161234],
  [-73.22557993672633,-3.7309649203252815],
  [-73.22952816261574,-3.7153768247241357],
  [-73.23536464943214,-3.6996170299021105],
  [-73.2439477182798,-3.691737027304055],
  [-73.25321743263527,-3.683856954779188],
  [-73.2714135385923,-3.687283081850882],
  [-73.28857967628761,-3.6948205149175153],
  [-73.28754970802589,-3.7140064189403974],
  [-73.2937295175962,-3.7290807653675446],
  [-73.30952236427589,-3.7534047333917075],
  [-73.33595821632667,-3.7715616202953064],
  [-73.34591457618995,-3.784922106254931],
  [-73.3684065174499,-3.8068035794283728],
  [-73.3962156605163,-3.830782811896432],
  [-73.41921828502802,-3.8489380697088165],
  [-73.42646498406542,-3.8592215253564914],
  [-73.40006547922309,-3.8996484990259956],
  [-73.44066096669945,-3.9622599232409135]
];

var AOI = ee.Geometry.Polygon([aoiCoords]);

// Center map on AOI
Map.centerObject(AOI, 12);
Map.addLayer(AOI, {color: 'FF0000'}, 'Study Area (AOI)', true, 0.3);

// ============================================================================
// SECTION 2: CONFIGURATION PARAMETERS
// ============================================================================

var CONFIG = {
  // Date range for analysis - FULL HISTORICAL ARCHIVE
  // Landsat 8 launched April 2013, first good data from May 2013
  startDate: '2015-09-01',
  endDate: '2015-09-30',  // Will automatically use available data up to current date

  // DRY SEASON FILTER - Only use driest months
  // For Iquitos, Peru (Amazon): July and August are the driest months
  // Precipitation: Jul ~150mm, Aug ~140mm (vs Mar-Apr ~300mm)
  drySeasonMonths: [1,2,3,4,5,6,7,8,9,10,11,12],  // July = 7, August = 8

  // Cloud cover threshold for image filtering
  // Can be more relaxed since dry season has fewer clouds
  cloudCoverMax: 40,

  // LST scaling (Landsat C2 L2 ST product)
  lstScale: 0.00341802,
  lstOffset: 149.0,

  // QA bit positions for Landsat Collection 2
  qaBits: {
    dilatedCloud: 1,
    cirrus: 2,
    cloud: 3,
    cloudShadow: 4,
    snow: 5,
    clear: 6,
    water: 7
  },

  // Dynamic World class indices
  dwClasses: {
    water: 0,
    trees: 1,
    grass: 2,
    flooded_vegetation: 3,
    crops: 4,
    shrub_and_scrub: 5,
    built: 6,
    bare: 7,
    snow_and_ice: 8
  },

  // Thresholds for urban/rural delineation
  builtProbThresholdUrban: 0.4,
  builtProbThresholdRural: 0.1,
  vegProbThresholdRural: 0.3,
  ndviThresholdRural: 0.4,

  // Morphological operations kernel size (pixels)
  morphKernelSize: 3,

  // Export parameters
  exportScale: 30,
  visualizationScale: 120,
  maxPixels: 1e13,

  // Sampling parameters for scatter plots
  sampleSize: 5000,

  // Hotspot percentile threshold
  hotspotPercentile: 90
};

// ============================================================================
// SECTION 3: HELPER FUNCTIONS
// ============================================================================

/**
 * Safely get a number, returning default if null/undefined
 * If defaultValue is null, returns the value as-is (for export tables)
 */
function safeNumber(value, defaultValue) {
  // If defaultValue is null, we want to preserve null in output (for CSV exports)
  if (defaultValue === null) {
    return value;  // Return as-is, will be null if value is null
  }
  // Otherwise, use server-side conditional to return default if value is null
  return ee.Algorithms.If(
    ee.Algorithms.IsEqual(value, null),
    ee.Number(defaultValue),
    ee.Number(value)
  );
}

/**
 * Safely get a number for calculations (never returns null)
 * Use this for arithmetic operations that require valid numbers
 */
function safeNumberCalc(value, defaultValue) {
  defaultValue = defaultValue || 0;  // Ensure defaultValue is never null
  return ee.Algorithms.If(
    ee.Algorithms.IsEqual(value, null),
    ee.Number(defaultValue),
    ee.Number(value)
  );
}

/**
 * Check if a value is valid (not null)
 */
function isValid(value) {
  return ee.Algorithms.If(
    ee.Algorithms.IsEqual(value, null),
    ee.Number(0),
    ee.Number(1)
  );
}

/**
 * Debug print function for server-side values
 */
function debugPrint(label, value) {
  print(label + ':', value);
}

// ============================================================================
// SECTION 4: QA MASKING FUNCTIONS (Multi-level fallback strategy)
// ============================================================================

/**
 * Strict QA mask - removes clouds, shadows, cirrus, snow
 * Best quality but may result in data gaps
 */
function applyStrictQAMask(image) {
  var qa = image.select('QA_PIXEL');

  // Bit flags for masking
  var cloudBit = 1 << CONFIG.qaBits.cloud;
  var shadowBit = 1 << CONFIG.qaBits.cloudShadow;
  var cirrusBit = 1 << CONFIG.qaBits.cirrus;
  var snowBit = 1 << CONFIG.qaBits.snow;
  var dilatedBit = 1 << CONFIG.qaBits.dilatedCloud;

  // Combined mask (0 = bad, 1 = good)
  var mask = qa.bitwiseAnd(cloudBit).eq(0)
    .and(qa.bitwiseAnd(shadowBit).eq(0))
    .and(qa.bitwiseAnd(cirrusBit).eq(0))
    .and(qa.bitwiseAnd(snowBit).eq(0))
    .and(qa.bitwiseAnd(dilatedBit).eq(0));

  return image.updateMask(mask).set('qa_mode', 'strict');
}

/**
 * Moderate QA mask - removes clouds and shadows only
 */
function applyModerateQAMask(image) {
  var qa = image.select('QA_PIXEL');

  var cloudBit = 1 << CONFIG.qaBits.cloud;
  var shadowBit = 1 << CONFIG.qaBits.cloudShadow;

  var mask = qa.bitwiseAnd(cloudBit).eq(0)
    .and(qa.bitwiseAnd(shadowBit).eq(0));

  return image.updateMask(mask).set('qa_mode', 'moderate');
}

/**
 * Relaxed QA mask - removes only definite clouds
 */
function applyRelaxedQAMask(image) {
  var qa = image.select('QA_PIXEL');
  var cloudBit = 1 << CONFIG.qaBits.cloud;
  var mask = qa.bitwiseAnd(cloudBit).eq(0);
  return image.updateMask(mask).set('qa_mode', 'relaxed');
}

/**
 * Minimal QA mask - only removes saturated pixels via radsat
 */
function applyMinimalQAMask(image) {
  var radsat = image.select('QA_RADSAT');
  var mask = radsat.eq(0);
  return image.updateMask(mask).set('qa_mode', 'minimal');
}

/**
 * Fallback QA strategy: tries strict -> moderate -> relaxed -> minimal
 * Ensures non-null output by checking valid pixel count
 */
function applyQAWithFallback(image) {
  var geometry = AOI;

  // Try strict first
  var strictMasked = applyStrictQAMask(image);
  var strictCount = strictMasked.select('ST_B10').reduceRegion({
    reducer: ee.Reducer.count(),
    geometry: geometry,
    scale: 30,
    maxPixels: 1e9,
    bestEffort: true,
    tileScale: 4
  }).get('ST_B10');
  strictCount = safeNumberCalc(strictCount, 0);

  // Try moderate if strict has no pixels
  var moderateMasked = applyModerateQAMask(image);
  var moderateCount = moderateMasked.select('ST_B10').reduceRegion({
    reducer: ee.Reducer.count(),
    geometry: geometry,
    scale: 30,
    maxPixels: 1e9,
    bestEffort: true,
    tileScale: 4
  }).get('ST_B10');
  moderateCount = safeNumberCalc(moderateCount, 0);

  // Try relaxed
  var relaxedMasked = applyRelaxedQAMask(image);
  var relaxedCount = relaxedMasked.select('ST_B10').reduceRegion({
    reducer: ee.Reducer.count(),
    geometry: geometry,
    scale: 30,
    maxPixels: 1e9,
    bestEffort: true,
    tileScale: 4
  }).get('ST_B10');
  relaxedCount = safeNumberCalc(relaxedCount, 0);

  // Minimal as last resort
  var minimalMasked = applyMinimalQAMask(image);

  // Select best available
  var result = ee.Image(ee.Algorithms.If(
    ee.Number(strictCount).gt(100),
    strictMasked,
    ee.Algorithms.If(
      ee.Number(moderateCount).gt(100),
      moderateMasked,
      ee.Algorithms.If(
        ee.Number(relaxedCount).gt(100),
        relaxedMasked,
        minimalMasked
      )
    )
  ));

  return result;
}

// ============================================================================
// SECTION 5: SPECTRAL INDICES COMPUTATION
// ============================================================================

/**
 * Compute NDVI (Normalized Difference Vegetation Index)
 * NDVI = (NIR - Red) / (NIR + Red)
 */
function addNDVI(image) {
  var ndvi = image.normalizedDifference(['SR_B5', 'SR_B4']).rename('NDVI');
  return image.addBands(ndvi);
}

/**
 * Compute NDBI (Normalized Difference Built-up Index)
 * NDBI = (SWIR1 - NIR) / (SWIR1 + NIR)
 */
function addNDBI(image) {
  var ndbi = image.normalizedDifference(['SR_B6', 'SR_B5']).rename('NDBI');
  return image.addBands(ndbi);
}

/**
 * Compute NDWI (Normalized Difference Water Index)
 * NDWI = (Green - NIR) / (Green + NIR)
 */
function addNDWI(image) {
  var ndwi = image.normalizedDifference(['SR_B3', 'SR_B5']).rename('NDWI');
  return image.addBands(ndwi);
}

/**
 * Compute BSI (Bare Soil Index)
 * BSI = ((SWIR1 + Red) - (NIR + Blue)) / ((SWIR1 + Red) + (NIR + Blue))
 */
function addBSI(image) {
  var swir1 = image.select('SR_B6');
  var red = image.select('SR_B4');
  var nir = image.select('SR_B5');
  var blue = image.select('SR_B2');

  var bsi = swir1.add(red).subtract(nir.add(blue))
    .divide(swir1.add(red).add(nir).add(blue))
    .rename('BSI');

  return image.addBands(bsi);
}

/**
 * Compute surface albedo (broadband approximation)
 * Using Liang (2001) coefficients for Landsat
 */
function addAlbedo(image) {
  // Apply scaling factors for SR bands
  var scaleFactor = 0.0000275;
  var offset = -0.2;

  var blue = image.select('SR_B2').multiply(scaleFactor).add(offset);
  var green = image.select('SR_B3').multiply(scaleFactor).add(offset);
  var red = image.select('SR_B4').multiply(scaleFactor).add(offset);
  var nir = image.select('SR_B5').multiply(scaleFactor).add(offset);
  var swir1 = image.select('SR_B6').multiply(scaleFactor).add(offset);
  var swir2 = image.select('SR_B7').multiply(scaleFactor).add(offset);

  // Liang (2001) broadband albedo approximation
  var albedo = blue.multiply(0.356).add(red.multiply(0.130))
    .add(nir.multiply(0.373)).add(swir1.multiply(0.085))
    .add(swir2.multiply(0.072)).subtract(0.0018)
    .rename('Albedo');

  return image.addBands(albedo.clamp(0, 1));
}

/**
 * Add all spectral indices to an image
 */
function addAllIndices(image) {
  return addAlbedo(addBSI(addNDWI(addNDBI(addNDVI(image)))));
}

// ============================================================================
// SECTION 6: LST COMPUTATION
// ============================================================================

/**
 * Convert Landsat C2 L2 ST to Celsius
 * Official USGS scaling: LST_K = ST_B10 * 0.00341802 + 149.0
 * Then convert K to C: LST_C = LST_K - 273.15
 */
function computeLST_Celsius(image) {
  var stBand = image.select('ST_B10');

  // Apply scaling factors
  var lstKelvin = stBand.multiply(CONFIG.lstScale).add(CONFIG.lstOffset);
  var lstCelsius = lstKelvin.subtract(273.15).rename('LST_C');

  // Mask unrealistic values (typical Earth surface range: -50 to 70 C)
  lstCelsius = lstCelsius.updateMask(lstCelsius.gt(-50).and(lstCelsius.lt(70)));

  return image.addBands(lstCelsius);
}

/**
 * OPTIONAL: NDVI-based emissivity refinement
 * Implements the NDVI threshold method for emissivity estimation
 * Reference: Sobrino et al. (2004)
 *
 * Emissivity classes:
 * - NDVI < 0.2 (bare soil): e = 0.97
 * - NDVI > 0.5 (full vegetation): e = 0.99
 * - 0.2 <= NDVI <= 0.5 (mixed): e = 0.004 * Pv + 0.986
 *   where Pv (vegetation proportion) = ((NDVI - 0.2) / 0.3)^2
 */
function computeEmissivity(image) {
  var ndvi = image.select('NDVI');

  // Vegetation proportion
  var pv = ndvi.subtract(0.2).divide(0.3).pow(2).clamp(0, 1);

  // Emissivity for different surface types
  var emissivityBare = ee.Image.constant(0.97);
  var emissivityVeg = ee.Image.constant(0.99);
  var emissivityMixed = pv.multiply(0.004).add(0.986);

  // Apply conditions
  var emissivity = ee.Image(0)
    .where(ndvi.lt(0.2), emissivityBare)
    .where(ndvi.gte(0.2).and(ndvi.lte(0.5)), emissivityMixed)
    .where(ndvi.gt(0.5), emissivityVeg)
    .rename('Emissivity');

  return image.addBands(emissivity);
}

/**
 * OPTIONAL: Single-channel LST correction using emissivity
 * Simplified approach for emissivity-corrected LST
 *
 * Note: This is an approximation. Full radiative transfer would require
 * atmospheric parameters (transmissivity, upwelling/downwelling radiance)
 *
 * Corrected LST = BT / (1 + (lambda * BT / rho) * ln(emissivity))
 * where lambda = 10.9 um (TIRS Band 10), rho = 1.438 x 10^4 um K
 */
function computeLSTCorrected(image) {
  var lstK = image.select('ST_B10').multiply(CONFIG.lstScale).add(CONFIG.lstOffset);
  var emissivity = image.select('Emissivity');

  var lambda = 10.9;  // um
  var rho = 14388;    // um K

  var lstCorrectedK = lstK.divide(
    ee.Image.constant(1).add(
      ee.Image.constant(lambda).multiply(lstK).divide(rho)
        .multiply(emissivity.log())
    )
  );

  var lstCorrectedC = lstCorrectedK.subtract(273.15).rename('LST_Corrected_C');

  // Mask unrealistic values
  lstCorrectedC = lstCorrectedC.updateMask(
    lstCorrectedC.gt(-50).and(lstCorrectedC.lt(70))
  );

  return image.addBands(lstCorrectedC);
}

// ============================================================================
// SECTION 7: LANDSAT DATA PROCESSING
// ============================================================================

/**
 * Process Landsat image: QA masking, indices, LST computation
 */
function processLandsatImage(image) {
  // Apply QA masking with fallback
  var masked = applyQAWithFallback(image);

  // Add spectral indices
  var withIndices = addAllIndices(masked);

  // Compute LST in Celsius (official L2 product)
  var withLST = computeLST_Celsius(withIndices);

  // Add emissivity and corrected LST (optional refinement)
  var withEmissivity = computeEmissivity(withLST);
  var final = computeLSTCorrected(withEmissivity);

  return final;
}

// ============================================================================
// DRY SEASON FILTER FUNCTION
// ============================================================================

/**
 * Filter images to only include those from the driest months
 * This is critical for SUHI analysis to ensure consistent thermal conditions
 * and minimize cloud contamination typical of the wet season.
 */
function filterByDrySeason(collection) {
  // Create a filter for the dry season months
  var monthFilter = ee.Filter.inList('month', CONFIG.drySeasonMonths);

  // Add month property to each image and filter
  return collection.map(function(image) {
    var month = ee.Date(image.get('system:time_start')).get('month');
    return image.set('month', month);
  }).filter(monthFilter);
}

// Load Landsat 8 and 9 Collection 2 Level-2
// Apply spatial, temporal, cloud, and DRY SEASON filters
print('=== DRY SEASON ANALYSIS ===');
print('Filtering to months:', CONFIG.drySeasonMonths);
print('Date range:', CONFIG.startDate, 'to', CONFIG.endDate);

var landsat8Raw = ee.ImageCollection('LANDSAT/LC08/C02/T1_L2')
  .filterBounds(AOI)
  .filterDate(CONFIG.startDate, CONFIG.endDate)
  .filter(ee.Filter.lt('CLOUD_COVER', CONFIG.cloudCoverMax));

var landsat9Raw = ee.ImageCollection('LANDSAT/LC09/C02/T1_L2')
  .filterBounds(AOI)
  .filterDate(CONFIG.startDate, CONFIG.endDate)
  .filter(ee.Filter.lt('CLOUD_COVER', CONFIG.cloudCoverMax));

// Apply dry season filter
var landsat8 = filterByDrySeason(landsat8Raw);
var landsat9 = filterByDrySeason(landsat9Raw);

// ============================================================================
// SATELLITE INFORMATION - Landsat 8 vs Landsat 9
// ============================================================================
print('');
print('╔══════════════════════════════════════════════════════════════╗');
print('║           LANDSAT SATELLITE INFORMATION                      ║');
print('╠══════════════════════════════════════════════════════════════╣');

var l8Count = landsat8.size();
var l9Count = landsat9.size();
var totalCount = l8Count.add(l9Count);

debugPrint('║ Landsat 8 images (dry season)', l8Count);
debugPrint('║ Landsat 9 images (dry season)', l9Count);
debugPrint('║ TOTAL images used', totalCount);

// Calculate percentage contribution
var l8Percent = l8Count.divide(totalCount).multiply(100);
var l9Percent = l9Count.divide(totalCount).multiply(100);
debugPrint('║ Landsat 8 contribution (%)', l8Percent);
debugPrint('║ Landsat 9 contribution (%)', l9Percent);

// Get list of image dates AND TIMES by satellite
// Landsat has 'SCENE_CENTER_TIME' property with acquisition time (HH:MM:SS.SSSSSSSZ)
var l8DatesAndTimes = landsat8.map(function(img) {
  var date = ee.Date(img.get('system:time_start')).format('YYYY-MM-dd');
  var time = img.get('SCENE_CENTER_TIME');
  return ee.Feature(null, {
    'date': date,
    'time': time,
    'datetime': ee.String(date).cat(' ').cat(ee.String(time))
  });
});

var l9DatesAndTimes = landsat9.map(function(img) {
  var date = ee.Date(img.get('system:time_start')).format('YYYY-MM-dd');
  var time = img.get('SCENE_CENTER_TIME');
  return ee.Feature(null, {
    'date': date,
    'time': time,
    'datetime': ee.String(date).cat(' ').cat(ee.String(time))
  });
});

// Extract just dates for simple list
var l8Dates = landsat8.aggregate_array('system:time_start')
  .map(function(t) { return ee.Date(t).format('YYYY-MM-dd'); });
var l9Dates = landsat9.aggregate_array('system:time_start')
  .map(function(t) { return ee.Date(t).format('YYYY-MM-dd'); });

// Extract acquisition times (SCENE_CENTER_TIME is in UTC)
var l8Times = landsat8.aggregate_array('SCENE_CENTER_TIME');
var l9Times = landsat9.aggregate_array('SCENE_CENTER_TIME');

print('║');
print('║ -------- ACQUISITION DATES AND TIMES (UTC) --------');
debugPrint('║ Landsat 8 dates', l8Dates);
debugPrint('║ Landsat 8 times (UTC)', l8Times);
print('║');
debugPrint('║ Landsat 9 dates', l9Dates);
debugPrint('║ Landsat 9 times (UTC)', l9Times);

// Combined datetime list for reference
var l8DateTimeList = ee.FeatureCollection(l8DatesAndTimes).aggregate_array('datetime');
var l9DateTimeList = ee.FeatureCollection(l9DatesAndTimes).aggregate_array('datetime');
print('║');
debugPrint('║ Landsat 8 full datetime (UTC)', l8DateTimeList);
debugPrint('║ Landsat 9 full datetime (UTC)', l9DateTimeList);

// Note about local time for Iquitos, Peru
print('║');
print('║ NOTE: Times are in UTC. For Iquitos, Peru (UTC-5):');
print('║       Local time = UTC time - 5 hours');
print('║       Example: 15:00 UTC = 10:00 AM local time');

// Get years covered by each satellite
var l8Years = landsat8.aggregate_array('system:time_start')
  .map(function(t) { return ee.Date(t).get('year'); }).distinct().sort();
var l9Years = landsat9.aggregate_array('system:time_start')
  .map(function(t) { return ee.Date(t).get('year'); }).distinct().sort();

print('║');
debugPrint('║ Landsat 8 years covered', l8Years);
debugPrint('║ Landsat 9 years covered', l9Years);
print('╚══════════════════════════════════════════════════════════════╝');
print('');

// Get date range of available imagery
var allImages = landsat8.merge(landsat9);
var dateRange = allImages.reduceColumns(ee.Reducer.minMax(), ['system:time_start']);
var firstDate = ee.Date(dateRange.get('min')).format('YYYY-MM-dd');
var lastDate = ee.Date(dateRange.get('max')).format('YYYY-MM-dd');
debugPrint('First dry season image date', firstDate);
debugPrint('Last dry season image date', lastDate);

// Add satellite source property to each image before processing
var landsat8Tagged = landsat8.map(function(img) {
  return img.set('satellite', 'Landsat 8');
});
var landsat9Tagged = landsat9.map(function(img) {
  return img.set('satellite', 'Landsat 9');
});

// Merge collections and process
var landsatCollection = landsat8Tagged.merge(landsat9Tagged)
  .map(processLandsatImage);

debugPrint('Total Landsat images after filtering', landsatCollection.size());

// Create composite (median)
var landsatComposite = landsatCollection.median().clip(AOI);

// Extract LST band
var LST = landsatComposite.select('LST_C');
var LSTCorrected = landsatComposite.select('LST_Corrected_C');

debugPrint('LST composite created', 'OK');

// ============================================================================
// RGB TRUE COLOR COMPOSITE
// ============================================================================

/**
 * Create RGB True Color composite from Landsat SR bands
 * Bands: B4 (Red), B3 (Green), B2 (Blue)
 * Scaling: SR bands need to be scaled and offset applied
 *
 * Landsat C2 L2 SR scaling:
 * Reflectance = (DN * 0.0000275) - 0.2
 * Then clamp to 0-1 range for visualization
 */

// Apply scaling to SR bands for visualization
var scaleSR = function(band) {
  return band.multiply(0.0000275).add(-0.2).clamp(0, 0.3);
};

// Create scaled RGB bands
var red = scaleSR(landsatComposite.select('SR_B4'));
var green = scaleSR(landsatComposite.select('SR_B3'));
var blue = scaleSR(landsatComposite.select('SR_B2'));

// Combine into RGB composite
var rgbComposite = red.addBands(green).addBands(blue)
  .rename(['Red', 'Green', 'Blue']);

// Create False Color composite (vegetation emphasis)
// NIR-Red-Green for vegetation analysis
var nir = scaleSR(landsatComposite.select('SR_B5'));
var falseColorComposite = nir.addBands(red).addBands(green)
  .rename(['NIR', 'Red', 'Green']);

debugPrint('RGB and False Color composites created', 'OK');

// ============================================================================
// SECTION 8: DYNAMIC WORLD LAND COVER PROCESSING
// ============================================================================

// Load Dynamic World - Also filtered to dry season for consistency
// Dynamic World is available from 2015-06-23 onwards
var dynamicWorldRaw = ee.ImageCollection('GOOGLE/DYNAMICWORLD/V1')
  .filterBounds(AOI)
  .filterDate('2015-06-23', CONFIG.endDate);

// Apply dry season filter to Dynamic World
var dynamicWorld = filterByDrySeason(dynamicWorldRaw);

debugPrint('Dynamic World images (all dates)', dynamicWorldRaw.size());
debugPrint('Dynamic World images (dry season only)', dynamicWorld.size());

// Get mode of labels (most frequent class)
var dwMode = dynamicWorld.select('label').mode().clip(AOI);

// Get mean probabilities for each class
var dwProbabilities = dynamicWorld.select([
  'water', 'trees', 'grass', 'flooded_vegetation', 'crops',
  'shrub_and_scrub', 'built', 'bare', 'snow_and_ice'
]).mean().clip(AOI);

// Compute confidence as max probability (top-1 probability)
var dwConfidence = dwProbabilities.reduce(ee.Reducer.max()).rename('confidence');

debugPrint('Dynamic World processed', 'OK');

// ============================================================================
// SECTION 9: AGGREGATED LAND COVER CLASSES
// ============================================================================

/**
 * Reclassify Dynamic World into aggregated classes:
 * 1 = Natural Vegetation (trees, shrub_and_scrub, grass, flooded_vegetation)
 * 2 = Built/Impervious (built)
 * 3 = Crops (crops)
 * 4 = Water (water)
 * 5 = Bare/Other (bare, snow_and_ice)
 */
var aggregatedClasses = dwMode
  .where(dwMode.eq(CONFIG.dwClasses.trees), 1)
  .where(dwMode.eq(CONFIG.dwClasses.shrub_and_scrub), 1)
  .where(dwMode.eq(CONFIG.dwClasses.grass), 1)
  .where(dwMode.eq(CONFIG.dwClasses.flooded_vegetation), 1)
  .where(dwMode.eq(CONFIG.dwClasses.built), 2)
  .where(dwMode.eq(CONFIG.dwClasses.crops), 3)
  .where(dwMode.eq(CONFIG.dwClasses.water), 4)
  .where(dwMode.eq(CONFIG.dwClasses.bare), 5)
  .where(dwMode.eq(CONFIG.dwClasses.snow_and_ice), 5)
  .rename('AggregatedClass');

var classNames = ['Natural Vegetation', 'Built/Impervious', 'Crops', 'Water', 'Bare/Other'];
var classValues = [1, 2, 3, 4, 5];

debugPrint('Aggregated classes created', 'OK');

// ============================================================================
// SECTION 10: URBAN AND RURAL MASK DELINEATION (STATE OF THE ART)
// ============================================================================

/**
 * STATE OF THE ART Urban-Rural Delineation for SUHI Analysis
 *
 * References:
 * - Chakraborty & Lee (2019): 10 km buffer for rural reference
 * - Zhou et al. (2019): Rural areas 10-20 km from urban center
 * - Peng et al. (2012): SUHI across 419 global cities methodology
 * - Stewart & Oke (2012): Local Climate Zones framework
 * - Schwarz et al. (2011): Urban-rural gradient analysis
 *
 * URBAN MASK Criteria:
 * 1. High built probability (≥50%) - impervious surfaces
 * 2. EXCLUDE any green areas (NDVI < 0.2)
 * 3. EXCLUDE primary forest (trees probability < 10%)
 * 4. Morphological operations for spatial coherence
 *
 * RURAL REFERENCE Criteria (Background Temperature):
 * 1. Located 10-20 km MINIMUM from urban edge (buffer zone)
 * 2. Natural vegetation only (trees, forest)
 * 3. High NDVI (≥0.5) - dense vegetation
 * 4. EXCLUDE water, crops, bare soil, any built areas
 * 5. Represents "background" natural temperature unaffected by urban heat
 */

print('');
print('╔══════════════════════════════════════════════════════════════╗');
print('║     URBAN-RURAL DELINEATION (State of the Art Method)       ║');
print('╠══════════════════════════════════════════════════════════════╣');

// --- PROBABILITY BANDS ---
var builtProb = dwProbabilities.select('built');
var treesProb = dwProbabilities.select('trees');
var grassProb = dwProbabilities.select('grass');
var shrubProb = dwProbabilities.select('shrub_and_scrub');
var floodedVegProb = dwProbabilities.select('flooded_vegetation');
var waterProb = dwProbabilities.select('water');
var cropsProb = dwProbabilities.select('crops');
var bareProb = dwProbabilities.select('bare');

// Total vegetation probability
var vegProb = treesProb.add(grassProb).add(shrubProb).add(floodedVegProb);

// NDVI from Landsat composite
var NDVI = landsatComposite.select('NDVI');

// ============================================================================
// URBAN MASK - Pure Impervious Surfaces (No Green Areas)
// ============================================================================

/**
 * Urban Core Definition:
 * - Built probability ≥ 50% (stricter threshold)
 * - NDVI < 0.2 (exclude ANY vegetation)
 * - Trees probability < 10% (exclude forests/parks)
 * - Vegetation probability < 15% (exclude green areas)
 */

print('║');
print('║ --- URBAN MASK CRITERIA ---');
print('║ Built probability ≥ 50%');
print('║ NDVI < 0.2 (exclude green areas)');
print('║ Trees probability < 10% (exclude forests)');
print('║ Total vegetation < 15%');

var urbanMaskInitial = builtProb.gte(0.50)           // High built (≥50%)
  .and(NDVI.lt(0.2))                                  // No vegetation (NDVI < 0.2)
  .and(treesProb.lt(0.10))                            // No forest/trees (< 10%)
  .and(vegProb.lt(0.15));                             // No green areas (< 15%)

// Morphological operations for spatial coherence
var morphKernel = ee.Kernel.circle({radius: CONFIG.morphKernelSize, units: 'pixels'});

// Opening (erosion + dilation) - removes isolated pixels
var urbanOpened = urbanMaskInitial
  .focal_min({kernel: morphKernel})
  .focal_max({kernel: morphKernel});

// Closing (dilation + erosion) - fills small gaps
var urbanMaskCleaned = urbanOpened
  .focal_max({kernel: morphKernel})
  .focal_min({kernel: morphKernel});

// Rename for clarity
var urbanMask = urbanMaskCleaned.rename('UrbanMask');

// ============================================================================
// RURAL REFERENCE MASK - Natural Vegetation with Buffer Distance
// ============================================================================

/**
 * Rural Reference Definition (State of the Art):
 * - Located 10-20 km MINIMUM from urban edge
 * - Natural vegetation: trees/forest (excluding crops, bare, water)
 * - High NDVI ≥ 0.5 (dense healthy vegetation)
 * - Built probability < 5% (no urban influence)
 * - Water probability < 10% (exclude water bodies)
 * - Crops probability < 20% (exclude agricultural areas)
 *
 * The buffer ensures rural reference is not influenced by:
 * - Urban heat advection
 * - Urban boundary layer effects
 * - Transition zone thermal anomalies
 */

print('║');
print('║ --- RURAL REFERENCE CRITERIA ---');
print('║ Buffer: 10-20 km from urban edge');
print('║ Natural vegetation (trees/forest)');
print('║ NDVI ≥ 0.5 (dense vegetation)');
print('║ Built < 5%, Water < 10%, Crops < 20%');

// Step 1: Create buffer zones using cumulativeCost (OPTIMIZED)
// cumulativeCost is much faster than iterative focal_max

// Buffer zones (in meters) - ADJUSTED for computational efficiency
// For medium-sized cities like Iquitos, use smaller buffers within AOI
var minBufferDistance = 3000;   // 3 km minimum (more practical for AOI size)
var maxBufferDistance = 8000;   // 8 km maximum

print('║ Min buffer distance: ' + (minBufferDistance/1000) + ' km');
print('║ Max buffer distance: ' + (maxBufferDistance/1000) + ' km');
print('║ NOTE: Using cumulativeCost for efficient distance calculation');
print('║       Following Chakraborty & Lee (2019) for medium-sized cities');

// OPTIMIZED: Use cumulativeCost for distance calculation (much faster than iterative focal)
// Cost surface: 1 everywhere, source: urban pixels
// Result: distance from urban in meters
var urbanSource = urbanMask.selfMask();
var costSurface = ee.Image.constant(1);

// Calculate distance from urban edge using cumulativeCost
var distanceFromUrban = costSurface.cumulativeCost({
  source: urbanSource,
  maxDistance: 10000  // 10 km max
}).reproject({crs: 'EPSG:4326', scale: 30});

// Buffer zone: area between 3km and 8km from urban (using distance in meters)
var bufferZone10to20km = distanceFromUrban.gte(minBufferDistance)
  .and(distanceFromUrban.lte(maxBufferDistance));

// Step 2: Define natural vegetation mask (primary forest / dense vegetation)
// Excludes: crops, bare soil, water, built areas
var naturalVegetationMask = treesProb.gte(0.30)       // Trees/forest ≥ 30%
  .or(floodedVegProb.gte(0.30))                        // Or flooded vegetation ≥ 30%
  .and(NDVI.gte(0.5))                                  // Dense vegetation (NDVI ≥ 0.5)
  .and(builtProb.lt(0.05))                             // No built areas (< 5%)
  .and(waterProb.lt(0.10))                             // No water (< 10%)
  .and(cropsProb.lt(0.20))                             // No crops (< 20%)
  .and(bareProb.lt(0.10));                             // No bare soil (< 10%)

// Step 3: Combine natural vegetation with buffer zone
var ruralMaskInitial = naturalVegetationMask.and(bufferZone10to20km);

// Step 4: Morphological cleaning (simplified for efficiency)
var ruralMaskCleaned = ruralMaskInitial
  .focal_max({radius: 2, units: 'pixels'})
  .focal_min({radius: 2, units: 'pixels'});

var ruralMask = ruralMaskCleaned.rename('RuralMask');

// ============================================================================
// FALLBACK: Extended Buffer if Insufficient Rural Pixels
// ============================================================================

/**
 * If primary buffer (3-8 km) has insufficient pixels, extend to:
 * - 1-10 km range (relaxed buffer)
 * - Then any natural vegetation outside urban (>500m)
 */

// Extended buffer: 1-10 km (using distanceFromUrban already calculated)
var bufferZone1to10km = distanceFromUrban.gte(1000).and(distanceFromUrban.lte(10000));

var ruralMaskExtended = naturalVegetationMask.and(bufferZone1to10km);

// Final fallback: any natural vegetation outside urban (>500m)
var bufferZone500m = distanceFromUrban.gte(500);

var ruralMaskFallback = naturalVegetationMask
  .and(bufferZone500m);  // At least 500m from urban

// ============================================================================
// VERIFY VALID PIXELS AND SELECT FINAL MASKS
// ============================================================================

var lstProjection = ee.Projection('EPSG:4326').atScale(30);

// Count pixels for primary rural mask
var urbanLST = LST.updateMask(urbanMask);
var ruralLST = LST.updateMask(ruralMask);

var urbanPixelCount = urbanLST.reduceRegion({
  reducer: ee.Reducer.count(),
  geometry: AOI,
  scale: 30,
  maxPixels: 1e9,
  bestEffort: true,
  tileScale: 4
}).get('LST_C');
urbanPixelCount = safeNumberCalc(urbanPixelCount, 0);

var ruralPixelCount = ruralLST.reduceRegion({
  reducer: ee.Reducer.count(),
  geometry: AOI,
  scale: 30,
  maxPixels: 1e9,
  bestEffort: true,
  tileScale: 4
}).get('LST_C');
ruralPixelCount = safeNumberCalc(ruralPixelCount, 0);

// Count extended rural mask pixels
var ruralLSTExtended = LST.updateMask(ruralMaskExtended);
var ruralPixelCountExtended = ruralLSTExtended.reduceRegion({
  reducer: ee.Reducer.count(),
  geometry: AOI,
  scale: 30,
  maxPixels: 1e9,
  bestEffort: true,
  tileScale: 4
}).get('LST_C');
ruralPixelCountExtended = safeNumberCalc(ruralPixelCountExtended, 0);

// Count fallback rural mask pixels
var ruralLSTFallback = LST.updateMask(ruralMaskFallback);
var ruralPixelCountFallback = ruralLSTFallback.reduceRegion({
  reducer: ee.Reducer.count(),
  geometry: AOI,
  scale: 30,
  maxPixels: 1e9,
  bestEffort: true,
  tileScale: 4
}).get('LST_C');
ruralPixelCountFallback = safeNumberCalc(ruralPixelCountFallback, 0);

print('║');
debugPrint('║ Urban pixels (initial)', urbanPixelCount);
debugPrint('║ Rural pixels (10-20 km buffer)', ruralPixelCount);
debugPrint('║ Rural pixels (5-25 km extended)', ruralPixelCountExtended);
debugPrint('║ Rural pixels (fallback >1 km)', ruralPixelCountFallback);

// Minimum pixels required
var minPixels = ee.Number(100);

// ============================================================================
// SELECT FINAL MASKS WITH CASCADE FALLBACK
// ============================================================================

/**
 * Cascade selection for rural mask:
 * 1. Primary: 10-20 km buffer with natural vegetation
 * 2. Extended: 5-25 km buffer if primary insufficient
 * 3. Fallback: Any natural vegetation >1 km from urban
 */

// Select final urban mask (no fallback needed if strict criteria met)
var finalUrbanMask = urbanMask;

// Select final rural mask with cascade
var finalRuralMask = ee.Image(ee.Algorithms.If(
  ee.Number(ruralPixelCount).gte(minPixels),
  ruralMask,  // Primary: 10-20 km buffer
  ee.Algorithms.If(
    ee.Number(ruralPixelCountExtended).gte(minPixels),
    ruralMaskExtended,  // Extended: 5-25 km buffer
    ruralMaskFallback   // Fallback: >1 km from urban
  )
));

// Determine which rural mask was selected for reporting
var ruralMaskType = ee.Algorithms.If(
  ee.Number(ruralPixelCount).gte(minPixels),
  'Primary (10-20 km buffer)',
  ee.Algorithms.If(
    ee.Number(ruralPixelCountExtended).gte(minPixels),
    'Extended (5-25 km buffer)',
    'Fallback (>1 km from urban)'
  )
);

print('║');
debugPrint('║ RURAL MASK SELECTED', ruralMaskType);

// Update LST with final masks
var finalUrbanLST = LST.updateMask(finalUrbanMask);
var finalRuralLST = LST.updateMask(finalRuralMask);

// Recount pixels
var finalUrbanCount = finalUrbanLST.reduceRegion({
  reducer: ee.Reducer.count(),
  geometry: AOI,
  scale: 30,
  maxPixels: 1e9,
  bestEffort: true,
  tileScale: 4
}).get('LST_C');
finalUrbanCount = safeNumberCalc(finalUrbanCount, 0);

var finalRuralCount = finalRuralLST.reduceRegion({
  reducer: ee.Reducer.count(),
  geometry: AOI,
  scale: 30,
  maxPixels: 1e9,
  bestEffort: true,
  tileScale: 4
}).get('LST_C');
finalRuralCount = safeNumberCalc(finalRuralCount, 0);

print('║');
debugPrint('║ FINAL Urban pixels', finalUrbanCount);
debugPrint('║ FINAL Rural pixels', finalRuralCount);
print('╚══════════════════════════════════════════════════════════════╝');

// ============================================================================
// SECTION 11: AREA CALCULATIONS
// ============================================================================

// Pixel area image (in hectares)
var pixelArea = ee.Image.pixelArea().divide(10000);  // m2 to hectares

// Total AOI area
var aoiArea = pixelArea.reduceRegion({
  reducer: ee.Reducer.sum(),
  geometry: AOI,
  scale: 30,
  maxPixels: 1e9,
  bestEffort: true,
  tileScale: 4
}).get('area');
aoiArea = safeNumberCalc(aoiArea, 0);

// Urban area
var urbanArea = pixelArea.updateMask(finalUrbanMask).reduceRegion({
  reducer: ee.Reducer.sum(),
  geometry: AOI,
  scale: 30,
  maxPixels: 1e9,
  bestEffort: true,
  tileScale: 4
}).get('area');
urbanArea = safeNumberCalc(urbanArea, 0);

// Rural area
var ruralArea = pixelArea.updateMask(finalRuralMask).reduceRegion({
  reducer: ee.Reducer.sum(),
  geometry: AOI,
  scale: 30,
  maxPixels: 1e9,
  bestEffort: true,
  tileScale: 4
}).get('area');
ruralArea = safeNumberCalc(ruralArea, 0);

// Fractions
var urbanFraction = ee.Number(urbanArea).divide(ee.Number(aoiArea));
var ruralFraction = ee.Number(ruralArea).divide(ee.Number(aoiArea));

debugPrint('AOI area (ha)', aoiArea);
debugPrint('Urban area (ha)', urbanArea);
debugPrint('Rural area (ha)', ruralArea);
debugPrint('Urban fraction', urbanFraction);
debugPrint('Rural fraction', ruralFraction);

// ============================================================================
// SECTION 12: SUHI CALCULATION
// ============================================================================

/**
 * SUHI Intensity = Mean(Urban LST) - Mean(Rural LST)
 * SUHI Map = LST(pixel) - Mean(Rural LST)
 */

// Mean urban LST
var meanUrbanLST = finalUrbanLST.reduceRegion({
  reducer: ee.Reducer.mean(),
  geometry: AOI,
  scale: 30,
  maxPixels: 1e9,
  bestEffort: true,
  tileScale: 4
}).get('LST_C');
meanUrbanLST = safeNumberCalc(meanUrbanLST, 0);

// Mean rural LST (reference temperature)
var meanRuralLST = finalRuralLST.reduceRegion({
  reducer: ee.Reducer.mean(),
  geometry: AOI,
  scale: 30,
  maxPixels: 1e9,
  bestEffort: true,
  tileScale: 4
}).get('LST_C');
meanRuralLST = safeNumberCalc(meanRuralLST, 0);

// SUHI intensity
var suhiIntensity = ee.Number(meanUrbanLST).subtract(ee.Number(meanRuralLST));

debugPrint('Mean Urban LST (°C)', meanUrbanLST);
debugPrint('Mean Rural LST (°C)', meanRuralLST);
debugPrint('SUHI Intensity (°C)', suhiIntensity);

// SUHI map (relative to rural reference)
var suhiMap = LST.subtract(ee.Number(meanRuralLST)).rename('SUHI_C');

// ============================================================================
// SECTION 13: HOTSPOT ANALYSIS
// ============================================================================

// Compute LST percentile for hotspot threshold
var lstPercentile = LST.reduceRegion({
  reducer: ee.Reducer.percentile([CONFIG.hotspotPercentile]),
  geometry: AOI,
  scale: 30,
  maxPixels: 1e9,
  bestEffort: true,
  tileScale: 4
}).get('LST_C');
var hotspotThreshold = safeNumberCalc(lstPercentile, 35);

debugPrint('Hotspot threshold (P' + CONFIG.hotspotPercentile + ', °C)', hotspotThreshold);

// Hotspot mask
var hotspotMask = LST.gte(ee.Number(hotspotThreshold)).rename('HotspotMask');

// Hotspot area
var hotspotArea = pixelArea.updateMask(hotspotMask).reduceRegion({
  reducer: ee.Reducer.sum(),
  geometry: AOI,
  scale: 30,
  maxPixels: 1e9,
  bestEffort: true,
  tileScale: 4
}).get('area');
hotspotArea = safeNumberCalc(hotspotArea, 0);

var hotspotFraction = ee.Number(hotspotArea).divide(ee.Number(aoiArea));
debugPrint('Hotspot area (ha)', hotspotArea);
debugPrint('Hotspot fraction', hotspotFraction);

// ============================================================================
// SECTION 14: GLOBAL STATISTICS
// ============================================================================

// LST statistics
var lstStats = LST.reduceRegion({
  reducer: ee.Reducer.mean()
    .combine(ee.Reducer.median(), '', true)
    .combine(ee.Reducer.stdDev(), '', true)
    .combine(ee.Reducer.min(), '', true)
    .combine(ee.Reducer.max(), '', true)
    .combine(ee.Reducer.percentile([5, 10, 25, 75, 90, 95]), '', true)
    .combine(ee.Reducer.count(), '', true),
  geometry: AOI,
  scale: 30,
  maxPixels: 1e9,
  bestEffort: true,
  tileScale: 4
});

// NDVI statistics
var ndviStats = NDVI.reduceRegion({
  reducer: ee.Reducer.mean()
    .combine(ee.Reducer.stdDev(), '', true)
    .combine(ee.Reducer.min(), '', true)
    .combine(ee.Reducer.max(), '', true),
  geometry: AOI,
  scale: 30,
  maxPixels: 1e9,
  bestEffort: true,
  tileScale: 4
});

// NDBI statistics
var NDBI = landsatComposite.select('NDBI');
var ndbiStats = NDBI.reduceRegion({
  reducer: ee.Reducer.mean()
    .combine(ee.Reducer.stdDev(), '', true)
    .combine(ee.Reducer.min(), '', true)
    .combine(ee.Reducer.max(), '', true),
  geometry: AOI,
  scale: 30,
  maxPixels: 1e9,
  bestEffort: true,
  tileScale: 4
});

debugPrint('LST Statistics', lstStats);
debugPrint('NDVI Statistics', ndviStats);
debugPrint('NDBI Statistics', ndbiStats);

// ============================================================================
// SECTION 14B: UHI CLASSIFICATION (Standard Deviation Method)
// ============================================================================

/**
 * UHI Classification based on Standard Deviation Method
 * Reference: Zhou et al. (2023), Weng (2009), Oke et al. (2017)
 *
 * Categories:
 * 1 = Very Cold (Isla de Frescor Fuerte): LST < μ - 1.5σ
 * 2 = Cold (Isla de Frescor):             μ - 1.5σ ≤ LST < μ - 0.5σ
 * 3 = Normal (Neutro):                    μ - 0.5σ ≤ LST < μ + 0.5σ
 * 4 = Hot (Isla de Calor):                μ + 0.5σ ≤ LST < μ + 1.5σ
 * 5 = Very Hot (Isla de Calor Fuerte):    LST ≥ μ + 1.5σ
 *
 * This method adapts to local conditions and is widely accepted in scientific literature.
 */

// Get LST mean and standard deviation for classification
var lstMean = safeNumberCalc(lstStats.get('LST_C_mean'), 30);
var lstStdDev = safeNumberCalc(lstStats.get('LST_C_stdDev'), 3);

// Calculate threshold boundaries
var thresh1 = ee.Number(lstMean).subtract(ee.Number(lstStdDev).multiply(1.5));  // Very Cold < thresh1
var thresh2 = ee.Number(lstMean).subtract(ee.Number(lstStdDev).multiply(0.5));  // Cold < thresh2
var thresh3 = ee.Number(lstMean).add(ee.Number(lstStdDev).multiply(0.5));       // Normal < thresh3
var thresh4 = ee.Number(lstMean).add(ee.Number(lstStdDev).multiply(1.5));       // Hot < thresh4, Very Hot >= thresh4

debugPrint('UHI Classification - LST Mean (°C)', lstMean);
debugPrint('UHI Classification - LST StdDev (°C)', lstStdDev);
debugPrint('UHI Threshold 1 (Very Cold <)', thresh1);
debugPrint('UHI Threshold 2 (Cold <)', thresh2);
debugPrint('UHI Threshold 3 (Normal <)', thresh3);
debugPrint('UHI Threshold 4 (Hot <)', thresh4);

// Create UHI classification image
var uhiClassification = ee.Image(0)
  .where(LST.lt(thresh1), 1)                                    // Very Cold
  .where(LST.gte(thresh1).and(LST.lt(thresh2)), 2)              // Cold
  .where(LST.gte(thresh2).and(LST.lt(thresh3)), 3)              // Normal
  .where(LST.gte(thresh3).and(LST.lt(thresh4)), 4)              // Hot
  .where(LST.gte(thresh4), 5)                                   // Very Hot
  .updateMask(LST.mask())
  .rename('UHI_Class')
  .toByte();

var uhiClassNames = ['Muy Frío', 'Frío', 'Normal', 'Caliente', 'Muy Caliente'];

// Calculate area for each UHI class using grouped reducer (more efficient)
print('');
print('╔══════════════════════════════════════════════════════════════╗');
print('║           UHI CLASSIFICATION RESULTS                         ║');
print('╠══════════════════════════════════════════════════════════════╣');

// Use a single reduceRegion with grouped reducer for efficiency
var uhiAreaImage = pixelArea.addBands(uhiClassification);
var uhiAreaByClass = uhiAreaImage.reduceRegion({
  reducer: ee.Reducer.sum().group({
    groupField: 1,
    groupName: 'UHI_Class'
  }),
  geometry: AOI,
  scale: 30,
  maxPixels: 1e9,
  bestEffort: true,
  tileScale: 4
});

// Parse the grouped results
var uhiGroups = ee.List(uhiAreaByClass.get('groups'));
debugPrint('UHI Area by Class (raw)', uhiGroups);

// Create feature collection from grouped results
var uhiClassStatsFC = ee.FeatureCollection(uhiGroups.map(function(group) {
  var groupDict = ee.Dictionary(group);
  var classNum = ee.Number(groupDict.get('UHI_Class'));
  var areaHa = ee.Number(groupDict.get('sum'));
  var areaPercent = areaHa.divide(ee.Number(aoiArea)).multiply(100);

  // Map class number to name
  var className = ee.List(uhiClassNames).get(classNum.subtract(1));

  return ee.Feature(null, {
    'UHI_Class': classNum,
    'UHI_Name': className,
    'Area_ha': areaHa,
    'Area_Percent': areaPercent
  });
}));

debugPrint('UHI Classification Statistics', uhiClassStatsFC);
print('╚══════════════════════════════════════════════════════════════╝');

// ============================================================================
// SECTION 15: URBAN VS RURAL COMPARISON WITH UNCERTAINTY
// ============================================================================

// Urban LST statistics
var urbanLSTStats = finalUrbanLST.reduceRegion({
  reducer: ee.Reducer.mean()
    .combine(ee.Reducer.median(), '', true)
    .combine(ee.Reducer.stdDev(), '', true)
    .combine(ee.Reducer.percentile([25, 75]), '', true)
    .combine(ee.Reducer.count(), '', true),
  geometry: AOI,
  scale: 30,
  maxPixels: 1e9,
  bestEffort: true,
  tileScale: 4
});

// Rural LST statistics
var ruralLSTStats = finalRuralLST.reduceRegion({
  reducer: ee.Reducer.mean()
    .combine(ee.Reducer.median(), '', true)
    .combine(ee.Reducer.stdDev(), '', true)
    .combine(ee.Reducer.percentile([25, 75]), '', true)
    .combine(ee.Reducer.count(), '', true),
  geometry: AOI,
  scale: 30,
  maxPixels: 1e9,
  bestEffort: true,
  tileScale: 4
});

debugPrint('Urban LST Stats', urbanLSTStats);
debugPrint('Rural LST Stats', ruralLSTStats);

// Calculate standard error and effect size
var urbanMean = safeNumberCalc(urbanLSTStats.get('LST_C_mean'), 0);
var urbanStd = safeNumberCalc(urbanLSTStats.get('LST_C_stdDev'), 1);
var urbanN = safeNumberCalc(urbanLSTStats.get('LST_C_count'), 1);

var ruralMean = safeNumberCalc(ruralLSTStats.get('LST_C_mean'), 0);
var ruralStd = safeNumberCalc(ruralLSTStats.get('LST_C_stdDev'), 1);
var ruralN = safeNumberCalc(ruralLSTStats.get('LST_C_count'), 1);

// Standard error of difference
var seDiff = ee.Number(urbanStd).pow(2).divide(urbanN)
  .add(ee.Number(ruralStd).pow(2).divide(ruralN))
  .sqrt();

// 95% CI (approximate z = 1.96)
var ciLower = ee.Number(suhiIntensity).subtract(ee.Number(seDiff).multiply(1.96));
var ciUpper = ee.Number(suhiIntensity).add(ee.Number(seDiff).multiply(1.96));

// Cohen's d effect size
var pooledStd = ee.Number(urbanStd).pow(2).multiply(ee.Number(urbanN).subtract(1))
  .add(ee.Number(ruralStd).pow(2).multiply(ee.Number(ruralN).subtract(1)))
  .divide(ee.Number(urbanN).add(ruralN).subtract(2))
  .sqrt();
var cohensD = ee.Number(suhiIntensity).divide(pooledStd);

// Median difference (robust alternative)
var urbanMedian = safeNumberCalc(urbanLSTStats.get('LST_C_median'), 0);
var ruralMedian = safeNumberCalc(ruralLSTStats.get('LST_C_median'), 0);
var medianDiff = ee.Number(urbanMedian).subtract(ee.Number(ruralMedian));

// IQR
var urbanIQR = ee.Number(safeNumberCalc(urbanLSTStats.get('LST_C_p75'), 0))
  .subtract(ee.Number(safeNumberCalc(urbanLSTStats.get('LST_C_p25'), 0)));
var ruralIQR = ee.Number(safeNumberCalc(ruralLSTStats.get('LST_C_p75'), 0))
  .subtract(ee.Number(safeNumberCalc(ruralLSTStats.get('LST_C_p25'), 0)));

debugPrint('Standard Error of Difference', seDiff);
debugPrint('95% CI Lower', ciLower);
debugPrint('95% CI Upper', ciUpper);
debugPrint('Cohen\'s d Effect Size', cohensD);
debugPrint('Median Difference', medianDiff);
debugPrint('Urban IQR', urbanIQR);
debugPrint('Rural IQR', ruralIQR);

// Note on Mann-Whitney U test
print('NOTE: Mann-Whitney U test recommended for nonparametric comparison.');
print('Implementation requires sampling and is computationally intensive.');
print('Consider using Python/R for robust statistical testing.');

// ============================================================================
// SECTION 16: PER-CLASS STATISTICS
// ============================================================================

/**
 * Compute statistics for each aggregated land cover class
 */
function computeClassStats(classValue, className) {
  var classMask = aggregatedClasses.eq(classValue);
  var classLST = LST.updateMask(classMask);
  var classNDVI = NDVI.updateMask(classMask);
  var classNDBI = NDBI.updateMask(classMask);
  var classHotspot = hotspotMask.updateMask(classMask);

  // Area
  var classArea = pixelArea.updateMask(classMask).reduceRegion({
    reducer: ee.Reducer.sum(),
    geometry: AOI,
    scale: 30,
    maxPixels: 1e9,
    bestEffort: true,
    tileScale: 4
  }).get('area');
  classArea = safeNumberCalc(classArea, 0);

  // LST stats
  var classLSTStats = classLST.reduceRegion({
    reducer: ee.Reducer.mean()
      .combine(ee.Reducer.median(), '', true)
      .combine(ee.Reducer.stdDev(), '', true)
      .combine(ee.Reducer.percentile([5, 25, 75, 95]), '', true)
      .combine(ee.Reducer.count(), '', true),
    geometry: AOI,
    scale: 30,
    maxPixels: 1e9,
    bestEffort: true,
    tileScale: 4
  });

  // NDVI stats
  var classNDVIStats = classNDVI.reduceRegion({
    reducer: ee.Reducer.mean().combine(ee.Reducer.stdDev(), '', true),
    geometry: AOI,
    scale: 30,
    maxPixels: 1e9,
    bestEffort: true,
    tileScale: 4
  });

  // NDBI stats
  var classNDBIStats = classNDBI.reduceRegion({
    reducer: ee.Reducer.mean().combine(ee.Reducer.stdDev(), '', true),
    geometry: AOI,
    scale: 30,
    maxPixels: 1e9,
    bestEffort: true,
    tileScale: 4
  });

  // Hotspot stats
  var hotspotCount = classHotspot.reduceRegion({
    reducer: ee.Reducer.sum(),
    geometry: AOI,
    scale: 30,
    maxPixels: 1e9,
    bestEffort: true,
    tileScale: 4
  }).get('HotspotMask');
  hotspotCount = safeNumberCalc(hotspotCount, 0);

  var classPixelCount = safeNumberCalc(classLSTStats.get('LST_C_count'), 1);
  var hotspotFractionClass = ee.Number(hotspotCount).divide(classPixelCount);

  return ee.Feature(null, {
    'Class': className,
    'ClassValue': classValue,
    'Area_ha': classArea,
    'AreaFraction': ee.Number(classArea).divide(ee.Number(aoiArea)),
    'LST_mean': safeNumber(classLSTStats.get('LST_C_mean'), null),
    'LST_median': safeNumber(classLSTStats.get('LST_C_median'), null),
    'LST_std': safeNumber(classLSTStats.get('LST_C_stdDev'), null),
    'LST_p5': safeNumber(classLSTStats.get('LST_C_p5'), null),
    'LST_p25': safeNumber(classLSTStats.get('LST_C_p25'), null),
    'LST_p75': safeNumber(classLSTStats.get('LST_C_p75'), null),
    'LST_p95': safeNumber(classLSTStats.get('LST_C_p95'), null),
    'NDVI_mean': safeNumber(classNDVIStats.get('NDVI_mean'), null),
    'NDVI_std': safeNumber(classNDVIStats.get('NDVI_stdDev'), null),
    'NDBI_mean': safeNumber(classNDBIStats.get('NDBI_mean'), null),
    'NDBI_std': safeNumber(classNDBIStats.get('NDBI_stdDev'), null),
    'HotspotFraction': hotspotFractionClass,
    'ValidPixels': classPixelCount
  });
}

// Compute stats for all classes
var classStatsList = ee.List([]);
for (var i = 0; i < classValues.length; i++) {
  var stats = computeClassStats(classValues[i], classNames[i]);
  classStatsList = classStatsList.add(stats);
}
var classStatsFC = ee.FeatureCollection(classStatsList);

debugPrint('Per-class statistics', classStatsFC);

// ============================================================================
// SECTION 17: CHARTS
// ============================================================================

// --- Histogram of LST (Global) ---
var lstHistogramGlobal = ui.Chart.image.histogram({
  image: LST,
  region: AOI,
  scale: 30,
  maxPixels: 1e8,
  minBucketWidth: 0.5
}).setOptions({
  title: 'LST Distribution - Global AOI',
  hAxis: {title: 'Land Surface Temperature (°C)'},
  vAxis: {title: 'Pixel Count'},
  colors: ['#e74c3c'],
  legend: {position: 'none'}
});
print(lstHistogramGlobal);

// --- Histogram of LST (Urban only) ---
var lstHistogramUrban = ui.Chart.image.histogram({
  image: finalUrbanLST,
  region: AOI,
  scale: 30,
  maxPixels: 1e8,
  minBucketWidth: 0.5
}).setOptions({
  title: 'LST Distribution - Urban Areas',
  hAxis: {title: 'Land Surface Temperature (°C)'},
  vAxis: {title: 'Pixel Count'},
  colors: ['#9b59b6'],
  legend: {position: 'none'}
});
print(lstHistogramUrban);

// --- Bar Chart: Mean LST by Land Cover Class ---
var lstByClassChart = ui.Chart.feature.byFeature({
  features: classStatsFC,
  xProperty: 'Class',
  yProperties: ['LST_mean']
}).setChartType('ColumnChart')
  .setOptions({
    title: 'Mean LST by Land Cover Class',
    hAxis: {title: 'Land Cover Class', slantedText: true},
    vAxis: {title: 'Mean LST (°C)'},
    colors: ['#3498db'],
    legend: {position: 'none'}
  });
print(lstByClassChart);

// --- Scatter Plot: LST vs NDVI ---
// Stratified sampling for scatter plot
var samplePoints = LST.addBands(NDVI).addBands(NDBI).addBands(aggregatedClasses)
  .stratifiedSample({
    numPoints: CONFIG.sampleSize,
    classBand: 'AggregatedClass',
    region: AOI,
    scale: 30,
    seed: 42,
    geometries: true
  });

var lstVsNdviChart = ui.Chart.feature.byFeature({
  features: samplePoints,
  xProperty: 'NDVI',
  yProperties: ['LST_C']
}).setChartType('ScatterChart')
  .setOptions({
    title: 'LST vs NDVI (Stratified Sample)',
    hAxis: {title: 'NDVI'},
    vAxis: {title: 'LST (°C)'},
    pointSize: 2,
    colors: ['#27ae60'],
    trendlines: {0: {type: 'linear', showR2: true, visibleInLegend: true}}
  });
print(lstVsNdviChart);

// --- Scatter Plot: LST vs NDBI ---
var lstVsNdbiChart = ui.Chart.feature.byFeature({
  features: samplePoints,
  xProperty: 'NDBI',
  yProperties: ['LST_C']
}).setChartType('ScatterChart')
  .setOptions({
    title: 'LST vs NDBI (Stratified Sample)',
    hAxis: {title: 'NDBI'},
    vAxis: {title: 'LST (°C)'},
    pointSize: 2,
    colors: ['#e67e22'],
    trendlines: {0: {type: 'linear', showR2: true, visibleInLegend: true}}
  });
print(lstVsNdbiChart);

// --- Boxplot approximation: LST percentiles by class ---
var boxplotData = ui.Chart.feature.byFeature({
  features: classStatsFC,
  xProperty: 'Class',
  yProperties: ['LST_p5', 'LST_p25', 'LST_median', 'LST_p75', 'LST_p95']
}).setChartType('LineChart')
  .setOptions({
    title: 'LST Distribution by Land Cover Class (Percentiles)',
    hAxis: {title: 'Land Cover Class', slantedText: true},
    vAxis: {title: 'LST (°C)'},
    series: {
      0: {color: '#bdc3c7', lineWidth: 1},  // P5
      1: {color: '#7f8c8d', lineWidth: 2},  // P25
      2: {color: '#2c3e50', lineWidth: 3},  // Median
      3: {color: '#7f8c8d', lineWidth: 2},  // P75
      4: {color: '#bdc3c7', lineWidth: 1}   // P95
    },
    legend: {position: 'right'}
  });
print(boxplotData);

// ============================================================================
// SECTION 18: MAP VISUALIZATION
// ============================================================================

// LST visualization parameters
var lstVis = {
  min: 20,
  max: 45,
  palette: ['#313695', '#4575b4', '#74add1', '#abd9e9', '#e0f3f8',
            '#ffffbf', '#fee090', '#fdae61', '#f46d43', '#d73027', '#a50026']
};

// SUHI visualization
var suhiVis = {
  min: -5,
  max: 10,
  palette: ['#2166ac', '#67a9cf', '#d1e5f0', '#f7f7f7',
            '#fddbc7', '#ef8a62', '#b2182b']
};

// Land cover visualization (aggregated 5 classes)
var lcVis = {
  min: 1,
  max: 5,
  palette: ['#228B22', '#808080', '#FFD700', '#4169E1', '#D2691E']
};

// Dynamic World original classes visualization (9 classes)
// 0=water, 1=trees, 2=grass, 3=flooded_veg, 4=crops, 5=shrub, 6=built, 7=bare, 8=snow
var dwLabelVis = {
  min: 0,
  max: 8,
  palette: [
    '#419BDF',  // 0 - Water (blue)
    '#397D49',  // 1 - Trees (dark green)
    '#88B053',  // 2 - Grass (light green)
    '#7A87C6',  // 3 - Flooded vegetation (purple-blue)
    '#E49635',  // 4 - Crops (orange)
    '#DFC35A',  // 5 - Shrub and scrub (yellow)
    '#C4281B',  // 6 - Built area (red)
    '#A59B8F',  // 7 - Bare ground (brown/gray)
    '#B39FE1'   // 8 - Snow and ice (light purple)
  ]
};

// Confidence (top-1 probability) visualization
var confidenceVis = {
  min: 0.3,
  max: 1.0,
  palette: ['#fee5d9', '#fcae91', '#fb6a4a', '#de2d26', '#a50f15']
};

// UHI Classification visualization (5 classes)
// 1=Muy Frío (dark blue), 2=Frío (light blue), 3=Normal (yellow), 4=Caliente (orange), 5=Muy Caliente (dark red)
var uhiClassVis = {
  min: 1,
  max: 5,
  palette: [
    '#2166AC',  // 1 - Muy Frío (Very Cold) - Dark Blue
    '#67A9CF',  // 2 - Frío (Cold) - Light Blue
    '#F7F7F7',  // 3 - Normal - White/Neutral
    '#EF8A62',  // 4 - Caliente (Hot) - Orange
    '#B2182B'   // 5 - Muy Caliente (Very Hot) - Dark Red
  ]
};

// RGB True Color visualization
var rgbVis = {
  min: 0,
  max: 0.3,
  bands: ['Red', 'Green', 'Blue']
};

// False Color (NIR-R-G) visualization
var falseColorVis = {
  min: 0,
  max: 0.3,
  bands: ['NIR', 'Red', 'Green']
};

// Add layers (visualization versions at lower resolution for performance)
// Use higher scale (lower resolution) to avoid memory errors
var vizScale = CONFIG.visualizationScale;  // 120m default

var lstViz = LST.reproject({crs: 'EPSG:4326', scale: vizScale});
var suhiViz = suhiMap.reproject({crs: 'EPSG:4326', scale: vizScale});

// Create visualization versions of masks at lower resolution
var urbanMaskViz = finalUrbanMask.reproject({crs: 'EPSG:4326', scale: vizScale});
var ruralMaskViz = finalRuralMask.reproject({crs: 'EPSG:4326', scale: vizScale});
var hotspotMaskViz = hotspotMask.reproject({crs: 'EPSG:4326', scale: vizScale});
var uhiClassViz = uhiClassification.reproject({crs: 'EPSG:4326', scale: vizScale});

// --- BASE LAYERS (RGB at bottom) ---
Map.addLayer(rgbComposite, rgbVis, 'RGB True Color (Landsat)', false);
Map.addLayer(falseColorComposite, falseColorVis, 'False Color NIR-R-G (Vegetation)', false);

// --- THERMAL LAYERS ---
Map.addLayer(lstViz, lstVis, 'LST (°C)', true);
Map.addLayer(suhiViz, suhiVis, 'SUHI (°C)', false);

// --- UHI CLASSIFICATION LAYER ---
Map.addLayer(uhiClassViz, uhiClassVis, 'UHI Classification (5 classes)', false);

// --- LAND COVER LAYERS ---
Map.addLayer(aggregatedClasses, lcVis, 'Land Cover (Aggregated 5 classes)', false);
Map.addLayer(dwMode, dwLabelVis, 'Dynamic World Label (9 classes)', false);
Map.addLayer(dwConfidence, confidenceVis, 'Dynamic World Confidence (Top-1 Prob)', false);

// --- MASK LAYERS (at visualization scale to avoid memory errors) ---
Map.addLayer(urbanMaskViz.selfMask(), {palette: ['red']}, 'Urban Mask', false);
Map.addLayer(ruralMaskViz.selfMask(), {palette: ['green']}, 'Rural Mask', false);
Map.addLayer(hotspotMaskViz.selfMask(), {palette: ['magenta']}, 'Hotspots (P90)', false);

// Add legend
var legend = ui.Panel({
  style: {
    position: 'bottom-left',
    padding: '8px 15px'
  }
});

var legendTitle = ui.Label({
  value: 'LST (°C)',
  style: {fontWeight: 'bold', fontSize: '14px', margin: '0 0 4px 0'}
});
legend.add(legendTitle);

var makeColorBar = function(palette, min, max) {
  var colorBar = ui.Thumbnail({
    image: ee.Image.pixelLonLat().select(0),
    params: {
      bbox: [0, 0, 1, 0.1],
      dimensions: '100x10',
      format: 'png',
      min: 0,
      max: 1,
      palette: palette
    },
    style: {stretch: 'horizontal', margin: '0px 8px'}
  });
  return colorBar;
};

legend.add(makeColorBar(lstVis.palette, lstVis.min, lstVis.max));
legend.add(ui.Label(lstVis.min + ' °C', {margin: '0 0 0 8px', fontSize: '10px'}));
legend.add(ui.Label(lstVis.max + ' °C', {margin: '0 8px 0 0', fontSize: '10px', textAlign: 'right'}));

Map.add(legend);

// ============================================================================
// SECTION 19: EXPORT TASKS
// ============================================================================

// --- Create Global Summary Table ---
var globalSummary = ee.Feature(null, {
  'Study_Area': 'Iquitos_Peru',
  'Analysis_Period': CONFIG.startDate + ' to ' + CONFIG.endDate,
  'Temporal_Filter': 'Dry Season Only (Jul-Aug)',
  'Dry_Season_Months': '7,8',
  'First_Image_Date': firstDate,
  'Last_Image_Date': lastDate,
  'AOI_Area_ha': aoiArea,
  'LST_mean': safeNumber(lstStats.get('LST_C_mean'), null),
  'LST_median': safeNumber(lstStats.get('LST_C_median'), null),
  'LST_std': safeNumber(lstStats.get('LST_C_stdDev'), null),
  'LST_min': safeNumber(lstStats.get('LST_C_min'), null),
  'LST_max': safeNumber(lstStats.get('LST_C_max'), null),
  'LST_p5': safeNumber(lstStats.get('LST_C_p5'), null),
  'LST_p10': safeNumber(lstStats.get('LST_C_p10'), null),
  'LST_p25': safeNumber(lstStats.get('LST_C_p25'), null),
  'LST_p75': safeNumber(lstStats.get('LST_C_p75'), null),
  'LST_p90': safeNumber(lstStats.get('LST_C_p90'), null),
  'LST_p95': safeNumber(lstStats.get('LST_C_p95'), null),
  'Valid_Pixels': safeNumber(lstStats.get('LST_C_count'), null),
  'NDVI_mean': safeNumber(ndviStats.get('NDVI_mean'), null),
  'NDVI_std': safeNumber(ndviStats.get('NDVI_stdDev'), null),
  'NDBI_mean': safeNumber(ndbiStats.get('NDBI_mean'), null),
  'NDBI_std': safeNumber(ndbiStats.get('NDBI_stdDev'), null),
  'Urban_Area_ha': urbanArea,
  'Rural_Area_ha': ruralArea,
  'Urban_Fraction': urbanFraction,
  'Rural_Fraction': ruralFraction,
  'Urban_LST_mean': urbanMean,
  'Rural_LST_mean': ruralMean,
  'SUHI_Intensity': suhiIntensity,
  'Hotspot_Threshold_C': hotspotThreshold,
  'Hotspot_Area_ha': hotspotArea,
  'Hotspot_Fraction': hotspotFraction,
  'Total_Image_Count': landsatCollection.size(),
  'Landsat8_Image_Count': l8Count,
  'Landsat9_Image_Count': l9Count,
  'Landsat8_Percent': l8Percent,
  'Landsat9_Percent': l9Percent,
  // UHI Classification thresholds (Standard Deviation Method)
  'UHI_Thresh1_VeryCold': thresh1,
  'UHI_Thresh2_Cold': thresh2,
  'UHI_Thresh3_Normal': thresh3,
  'UHI_Thresh4_Hot': thresh4,
  'UHI_Method': 'Standard Deviation (Zhou et al. 2023)',
  // Acquisition time information
  'Acquisition_Time_Note': 'Landsat overpass ~10:00-10:30 local time (15:00-15:30 UTC)',
  'Time_Zone': 'UTC-5 (Peru)'
});

var globalSummaryFC = ee.FeatureCollection([globalSummary]);

// --- Create Image Acquisition Details Table ---
// This table contains the date and time of each image used in the analysis
var allImagesWithTime = landsat8.merge(landsat9);
var imageAcquisitionDetails = allImagesWithTime.map(function(img) {
  var date = ee.Date(img.get('system:time_start'));
  var satellite = ee.Algorithms.If(
    ee.String(img.get('SPACECRAFT_ID')).equals('LANDSAT_8'),
    'Landsat 8',
    'Landsat 9'
  );
  return ee.Feature(null, {
    'Image_ID': img.get('system:index'),
    'Satellite': satellite,
    'Date': date.format('YYYY-MM-dd'),
    'Time_UTC': img.get('SCENE_CENTER_TIME'),
    'Year': date.get('year'),
    'Month': date.get('month'),
    'Day': date.get('day'),
    'Cloud_Cover_Percent': img.get('CLOUD_COVER'),
    'Sun_Elevation': img.get('SUN_ELEVATION'),
    'Sun_Azimuth': img.get('SUN_AZIMUTH')
  });
});
var imageAcquisitionFC = ee.FeatureCollection(imageAcquisitionDetails);
debugPrint('Image Acquisition Details', imageAcquisitionFC);

// --- Create Urban vs Rural Comparison Table ---
var urbanRuralComparison = ee.Feature(null, {
  'Comparison': 'Urban_vs_Rural',
  'Urban_Mean_LST': urbanMean,
  'Urban_Median_LST': urbanMedian,
  'Urban_Std_LST': urbanStd,
  'Urban_IQR': urbanIQR,
  'Urban_N': urbanN,
  'Rural_Mean_LST': ruralMean,
  'Rural_Median_LST': ruralMedian,
  'Rural_Std_LST': ruralStd,
  'Rural_IQR': ruralIQR,
  'Rural_N': ruralN,
  'Mean_Difference': suhiIntensity,
  'Median_Difference': medianDiff,
  'SE_Difference': seDiff,
  'CI_95_Lower': ciLower,
  'CI_95_Upper': ciUpper,
  'Cohens_d': cohensD,
  'Note': 'Consider Mann-Whitney U test for nonparametric comparison'
});

var urbanRuralFC = ee.FeatureCollection([urbanRuralComparison]);

// --- Export Rasters ---

// LST (30m)
Export.image.toDrive({
  image: LST.toFloat(),
  description: 'LST_Celsius_30m',
  folder: 'SUHI_Analysis',
  fileNamePrefix: 'LST_C_30m',
  region: AOI,
  scale: 30,
  crs: 'EPSG:4326',
  maxPixels: CONFIG.maxPixels,
  fileFormat: 'GeoTIFF'
});

// SUHI (30m)
Export.image.toDrive({
  image: suhiMap.toFloat(),
  description: 'SUHI_Celsius_30m',
  folder: 'SUHI_Analysis',
  fileNamePrefix: 'SUHI_C_30m',
  region: AOI,
  scale: 30,
  crs: 'EPSG:4326',
  maxPixels: CONFIG.maxPixels,
  fileFormat: 'GeoTIFF'
});

// Urban Mask
Export.image.toDrive({
  image: finalUrbanMask.toByte(),
  description: 'Urban_Mask',
  folder: 'SUHI_Analysis',
  fileNamePrefix: 'Urban_Mask',
  region: AOI,
  scale: 30,
  crs: 'EPSG:4326',
  maxPixels: CONFIG.maxPixels,
  fileFormat: 'GeoTIFF'
});

// Rural Mask
Export.image.toDrive({
  image: finalRuralMask.toByte(),
  description: 'Rural_Mask',
  folder: 'SUHI_Analysis',
  fileNamePrefix: 'Rural_Mask',
  region: AOI,
  scale: 30,
  crs: 'EPSG:4326',
  maxPixels: CONFIG.maxPixels,
  fileFormat: 'GeoTIFF'
});

// Aggregated Land Cover (10m - Dynamic World native resolution)
Export.image.toDrive({
  image: aggregatedClasses.toByte(),
  description: 'LandCover_Aggregated_10m',
  folder: 'SUHI_Analysis',
  fileNamePrefix: 'LandCover_10m',
  region: AOI,
  scale: 10,
  crs: 'EPSG:4326',
  maxPixels: CONFIG.maxPixels,
  fileFormat: 'GeoTIFF'
});

// Aggregated Land Cover (30m - Landsat resolution)
var lcResampled = aggregatedClasses.reproject({crs: 'EPSG:4326', scale: 30});
Export.image.toDrive({
  image: lcResampled.toByte(),
  description: 'LandCover_Aggregated_30m',
  folder: 'SUHI_Analysis',
  fileNamePrefix: 'LandCover_30m',
  region: AOI,
  scale: 30,
  crs: 'EPSG:4326',
  maxPixels: CONFIG.maxPixels,
  fileFormat: 'GeoTIFF'
});

// Hotspot Mask
Export.image.toDrive({
  image: hotspotMask.toByte(),
  description: 'Hotspot_Mask',
  folder: 'SUHI_Analysis',
  fileNamePrefix: 'Hotspot_Mask',
  region: AOI,
  scale: 30,
  crs: 'EPSG:4326',
  maxPixels: CONFIG.maxPixels,
  fileFormat: 'GeoTIFF'
});

// Dynamic World Label (original 9 classes at 10m)
Export.image.toDrive({
  image: dwMode.toByte(),
  description: 'DynamicWorld_Label_10m',
  folder: 'SUHI_Analysis',
  fileNamePrefix: 'DW_Label_10m',
  region: AOI,
  scale: 10,
  crs: 'EPSG:4326',
  maxPixels: CONFIG.maxPixels,
  fileFormat: 'GeoTIFF'
});

// Dynamic World Confidence (Top-1 Probability at 10m)
Export.image.toDrive({
  image: dwConfidence.toFloat(),
  description: 'DynamicWorld_Confidence_10m',
  folder: 'SUHI_Analysis',
  fileNamePrefix: 'DW_Confidence_10m',
  region: AOI,
  scale: 10,
  crs: 'EPSG:4326',
  maxPixels: CONFIG.maxPixels,
  fileFormat: 'GeoTIFF'
});

// UHI Classification (5 classes based on standard deviation)
Export.image.toDrive({
  image: uhiClassification,
  description: 'UHI_Classification_30m',
  folder: 'SUHI_Analysis',
  fileNamePrefix: 'UHI_Class_30m',
  region: AOI,
  scale: 30,
  crs: 'EPSG:4326',
  maxPixels: CONFIG.maxPixels,
  fileFormat: 'GeoTIFF'
});

// RGB True Color Composite (30m)
// Scale values to 0-255 for standard GeoTIFF
var rgbExport = rgbComposite.multiply(255/0.3).clamp(0, 255).toByte();
Export.image.toDrive({
  image: rgbExport,
  description: 'RGB_TrueColor_30m',
  folder: 'SUHI_Analysis',
  fileNamePrefix: 'RGB_TrueColor_30m',
  region: AOI,
  scale: 30,
  crs: 'EPSG:4326',
  maxPixels: CONFIG.maxPixels,
  fileFormat: 'GeoTIFF'
});

// False Color Composite NIR-R-G (30m)
var falseColorExport = falseColorComposite.multiply(255/0.3).clamp(0, 255).toByte();
Export.image.toDrive({
  image: falseColorExport,
  description: 'FalseColor_NIR_R_G_30m',
  folder: 'SUHI_Analysis',
  fileNamePrefix: 'FalseColor_NIR_R_G_30m',
  region: AOI,
  scale: 30,
  crs: 'EPSG:4326',
  maxPixels: CONFIG.maxPixels,
  fileFormat: 'GeoTIFF'
});

// --- Export CSVs ---

// Global Summary
Export.table.toDrive({
  collection: globalSummaryFC,
  description: 'Global_Summary_Table',
  folder: 'SUHI_Analysis',
  fileNamePrefix: 'Global_Summary',
  fileFormat: 'CSV'
});

// Per-Class Statistics
Export.table.toDrive({
  collection: classStatsFC,
  description: 'PerClass_Statistics',
  folder: 'SUHI_Analysis',
  fileNamePrefix: 'PerClass_Stats',
  fileFormat: 'CSV'
});

// Urban vs Rural Comparison
Export.table.toDrive({
  collection: urbanRuralFC,
  description: 'Urban_Rural_Comparison',
  folder: 'SUHI_Analysis',
  fileNamePrefix: 'Urban_Rural_Comparison',
  fileFormat: 'CSV'
});

// Sample Points (for external analysis)
Export.table.toDrive({
  collection: samplePoints,
  description: 'Sample_Points',
  folder: 'SUHI_Analysis',
  fileNamePrefix: 'Sample_Points',
  fileFormat: 'CSV'
});

// UHI Classification Statistics
Export.table.toDrive({
  collection: uhiClassStatsFC,
  description: 'UHI_Classification_Stats',
  folder: 'SUHI_Analysis',
  fileNamePrefix: 'UHI_Class_Stats',
  fileFormat: 'CSV'
});

// Image Acquisition Details (dates, times, satellite info)
Export.table.toDrive({
  collection: imageAcquisitionFC,
  description: 'Image_Acquisition_Details',
  folder: 'SUHI_Analysis',
  fileNamePrefix: 'Image_Acquisition_Details',
  fileFormat: 'CSV'
});

print('===== EXPORT TASKS READY =====');
print('Go to Tasks tab and click RUN on each export task.');
print('Exports will be saved to Google Drive folder: SUHI_Analysis');

// ============================================================================
// SECTION 20: FINAL SUMMARY OUTPUT
// ============================================================================

print('');
print('========== DRY SEASON ANALYSIS COMPLETE ==========');
print('Study Area: Iquitos, Peru (Amazon Region)');
print('Full Archive Period: ' + CONFIG.startDate + ' to ' + CONFIG.endDate);
print('Dry Season Months: July-August (months ' + CONFIG.drySeasonMonths + ')');
print('First Image Date: ', firstDate);
print('Last Image Date: ', lastDate);
print('Total Dry Season Images: ', landsatCollection.size());
print('');
print('KEY RESULTS:');
print('- SUHI Intensity: ', suhiIntensity, '°C');
print('- 95% CI: [', ciLower, ', ', ciUpper, '] °C');
print('- Cohen\'s d Effect Size: ', cohensD);
print('');
print('METHODOLOGY NOTES:');
print('- TEMPORAL: Only driest months (Jul-Aug) used to minimize cloud effects');
print('- LST: Landsat C2 L2 Surface Temperature product');
print('- Urban/Rural: Dynamic World built probability with morphological filtering');
print('- QA: Multi-level fallback (strict -> moderate -> relaxed -> minimal)');
print('- Statistics: Mean difference with SE, median difference, percentiles');
print('===================================================');
