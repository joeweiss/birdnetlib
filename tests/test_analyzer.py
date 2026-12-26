from birdnetlib import LargeRecording, Recording
from birdnetlib.analyzer import Analyzer, AnalyzerConfigurationError, LargeRecordingAnalyzer

from pprint import pprint
import pytest
import os
import tempfile
import csv
from unittest.mock import patch


def test_without_species_list():
    # Process file with command line utility, then process with python library and ensure equal commandline_results.

    lon = -120.7463
    lat = 35.4244
    week_48 = 18
    min_conf = 0.25
    input_path = os.path.join(os.path.dirname(__file__), "test_files/soundscape.wav")

    tf = tempfile.NamedTemporaryFile(suffix=".csv")
    output_path = tf.name

    # Process using python script as is.
    birdnet_analyzer_path = os.path.join(os.path.dirname(__file__), "BirdNET-Analyzer")

    cmd = f"python analyze.py --i '{input_path}' --o={output_path} --lat {lat} --lon {lon} --week {week_48} --min_conf {min_conf} --rtype=csv"
    print(cmd)
    os.system(f"cd {birdnet_analyzer_path}; {cmd}")

    with open(tf.name) as f:
        for line in f:
            print(line)

    with open(tf.name, newline="") as csvfile:
        # reader = csv.reader(csvfile, delimiter=";", quotechar="|")
        reader = csv.DictReader(csvfile)
        commandline_results = []
        for row in reader:
            commandline_results.append(
                {
                    "start_time": float(row["Start (s)"]),
                    "end_time": float(row["End (s)"]),
                    "common_name": row["Common name"],
                    "scientific_name": row["Scientific name"],
                    "confidence": float(row["Confidence"]),
                }
            )

    # pprint(commandline_results)
    assert len(commandline_results) > 0

    analyzer = Analyzer()
    recording = Recording(
        analyzer,
        input_path,
        lat=lat,
        lon=lon,
        week_48=week_48,
        min_conf=min_conf,
        return_all_detections=True,
    )
    recording.analyze()
    pprint(recording.detections)

    # Check that birdnetlib results match command line results.
    assert len(recording.detections) == 25
    # Check those that are predicted for location/date.
    detections_species_predicted = [
        i for i in recording.detections if i["is_predicted_for_location_and_date"]
    ]
    assert len(detections_species_predicted) == len(commandline_results)
    assert (
        len(analyzer.custom_species_list) == 195
    )  # Check that this matches the number printed by the cli version.

    # Check that detection confidence is float.
    assert isinstance(recording.detections[0]["confidence"], float)


def test_with_species_list_path():
    # Process file with command line utility, then process with python library and ensure equal commandline_results.

    lon = -120.7463
    lat = 35.4244
    week_48 = 18
    min_conf = 0.25
    input_path = os.path.join(os.path.dirname(__file__), "test_files/soundscape.wav")
    custom_list_path = os.path.join(
        os.path.dirname(__file__), "test_files/species_list.txt"
    )

    tf = tempfile.NamedTemporaryFile(suffix=".csv")
    output_path = tf.name

    # Process using python script as is.
    birdnet_analyzer_path = os.path.join(os.path.dirname(__file__), "BirdNET-Analyzer")

    cmd = f"python analyze.py --i '{input_path}' --o={output_path} --min_conf {min_conf} --slist {custom_list_path} --rtype=csv"
    os.system(f"cd {birdnet_analyzer_path}; {cmd}")

    with open(tf.name) as f:
        for line in f:
            print(line)

    with open(tf.name, newline="") as csvfile:
        # reader = csv.reader(csvfile, delimiter=";", quotechar="|")
        reader = csv.DictReader(csvfile)
        commandline_results = []
        for row in reader:
            commandline_results.append(
                {
                    "start_time": float(row["Start (s)"]),
                    "end_time": float(row["End (s)"]),
                    "common_name": row["Common name"],
                    "scientific_name": row["Scientific name"],
                    "confidence": float(row["Confidence"]),
                }
            )

    pprint(commandline_results)
    assert len(commandline_results) > 0

    analyzer = Analyzer(custom_species_list_path=custom_list_path)
    recording = Recording(
        analyzer,
        input_path,
        week_48=week_48,
        min_conf=min_conf,
    )
    recording.analyze()

    assert recording.duration == 120

    pprint(recording.detections)

    assert (
        commandline_results[0]["common_name"] == recording.detections[0]["common_name"]
    )

    commandline_birds = [i["common_name"] for i in commandline_results]
    detected_birds = [i["common_name"] for i in recording.detections]
    assert commandline_birds == detected_birds

    assert len(recording.detections) == len(commandline_results)
    assert (
        len(analyzer.custom_species_list) == 41
    )  # Check that this matches the number printed by the cli version.

    # Run a recording with lat/lon and throw an error when used with custom species list.
    with pytest.raises(ValueError):
        recording = Recording(
            analyzer,
            input_path,
            lon=lon,
            lat=lat,
            week_48=week_48,
            min_conf=min_conf,
        )
        recording.analyze()


def test_with_species_list():
    # Process file with command line utility, then process with python library and ensure equal commandline_results.

    lon = -120.7463
    lat = 35.4244
    week_48 = 18
    min_conf = 0.25
    input_path = os.path.join(os.path.dirname(__file__), "test_files/soundscape.wav")
    custom_list_path = os.path.join(
        os.path.dirname(__file__), "test_files/species_list.txt"
    )

    tf = tempfile.NamedTemporaryFile(suffix=".csv")
    output_path = tf.name

    # Process using python script as is.
    birdnet_analyzer_path = os.path.join(os.path.dirname(__file__), "BirdNET-Analyzer")

    cmd = f"python analyze.py --i '{input_path}' --o={output_path} --min_conf {min_conf} --slist {custom_list_path} --rtype=csv"
    os.system(f"cd {birdnet_analyzer_path}; {cmd}")

    with open(tf.name) as f:
        for line in f:
            print(line)

    with open(tf.name, newline="") as csvfile:
        # reader = csv.reader(csvfile, delimiter=";", quotechar="|")
        reader = csv.DictReader(csvfile)
        commandline_results = []
        for row in reader:
            commandline_results.append(
                {
                    "start_time": float(row["Start (s)"]),
                    "end_time": float(row["End (s)"]),
                    "common_name": row["Common name"],
                    "scientific_name": row["Scientific name"],
                    "confidence": float(row["Confidence"]),
                }
            )

    pprint(commandline_results)
    assert len(commandline_results) > 0

    custom_species_list = [
        "Accipiter cooperii_Cooper's Hawk",
        "Anas platyrhynchos_Mallard",
        "Baeolophus bicolor_Tufted Titmouse",
        "Branta canadensis_Canada Goose",
        "Bucephala albeola_Bufflehead",
        "Bucephala clangula_Common Goldeneye",
        "Buteo jamaicensis_Red-tailed Hawk",
        "Cardinalis cardinalis_Northern Cardinal",
        "Certhia americana_Brown Creeper",
        "Columba livia_Rock Pigeon",
        "Corvus brachyrhynchos_American Crow",
        "Corvus corax_Common Raven",
        "Cyanocitta cristata_Blue Jay",
        "Dryobates pubescens_Downy Woodpecker",
        "Dryobates villosus_Hairy Woodpecker",
        "Dryocopus pileatus_Pileated Woodpecker",
        "Haemorhous mexicanus_House Finch",
        "Haemorhous purpureus_Purple Finch",
        "Haliaeetus leucocephalus_Bald Eagle",
        "Junco hyemalis_Dark-eyed Junco",
        "Larus argentatus_Herring Gull",
        "Larus delawarensis_Ring-billed Gull",
        "Larus marinus_Great Black-backed Gull",
        "Lophodytes cucullatus_Hooded Merganser",
        "Melanerpes carolinus_Red-bellied Woodpecker",
        "Meleagris gallopavo_Wild Turkey",
        "Melospiza melodia_Song Sparrow",
        "Mergus merganser_Common Merganser",
        "Passer domesticus_House Sparrow",
        "Poecile atricapillus_Black-capped Chickadee",
        "Sialia sialis_Eastern Bluebird",
        "Sitta canadensis_Red-breasted Nuthatch",
        "Sitta carolinensis_White-breasted Nuthatch",
        "Spinus pinus_Pine Siskin",
        "Spinus tristis_American Goldfinch",
        "Spizelloides arborea_American Tree Sparrow",
        "Sturnus vulgaris_European Starling",
        "Thryothorus ludovicianus_Carolina Wren",
        "Turdus migratorius_American Robin",
        "Zenaida macroura_Mourning Dove",
        "Zonotrichia albicollis_White-throated Sparrow",
    ]

    analyzer = Analyzer(custom_species_list=custom_species_list)
    recording = Recording(
        analyzer,
        input_path,
        week_48=week_48,
        min_conf=min_conf,
    )
    recording.analyze()

    assert recording.duration == 120

    pprint(recording.detections)

    assert (
        commandline_results[0]["common_name"] == recording.detections[0]["common_name"]
    )
    assert "label" in recording.detections[0]
    assert (
        recording.detections[0]["label"]
        == f"{commandline_results[0]['scientific_name']}_{commandline_results[0]['common_name']}"
    )

    commandline_birds = [i["common_name"] for i in commandline_results]
    detected_birds = [i["common_name"] for i in recording.detections]
    assert commandline_birds == detected_birds

    assert len(recording.detections) == len(commandline_results)
    assert (
        len(analyzer.custom_species_list) == 41
    )  # Check that this matches the number printed by the cli version.

    # Run a recording with lat/lon and throw an error when used with custom species list.
    with pytest.raises(ValueError):
        recording = Recording(
            analyzer,
            input_path,
            lon=lon,
            lat=lat,
            week_48=week_48,
            min_conf=min_conf,
        )
        recording.analyze()


def test_custom_trained_analyzer():
    expected_message = "Using a custom-trained classifier requires both classifier_model_path and classifier_labels_path"

    with pytest.raises(AnalyzerConfigurationError) as exc_info:
        analyzer = Analyzer(classifier_model_path="/some/path/")
    assert str(exc_info.value) == expected_message

    with pytest.raises(AnalyzerConfigurationError) as exc_info:
        analyzer = Analyzer(classifier_labels_path="/some/path/")
    assert str(exc_info.value) == expected_message


def test_species_list_calls():
    lon = -120.7463
    lat = 35.4244
    week_48 = 18
    min_conf = 0.25
    analyzer = Analyzer()

    input_path = os.path.join(os.path.dirname(__file__), "test_files/soundscape.wav")

    # Run another recording, and check that the species generation isn't run again.
    with patch.object(
        analyzer,
        "return_predicted_species_list",
        wraps=analyzer.return_predicted_species_list,
    ) as wrapped_return_predicted_species_list:
        recording = Recording(
            analyzer,
            input_path,
            lon=lon,
            lat=lat,
            week_48=week_48,
            min_conf=min_conf,
        )
        recording.analyze()
        assert wrapped_return_predicted_species_list.call_count == 1

        # Second recording with the same position/time should not regerate the species list.
        recording = Recording(
            analyzer,
            input_path,
            lon=lon,
            lat=lat,
            week_48=week_48,
            min_conf=min_conf,
        )
        recording.analyze()
        assert wrapped_return_predicted_species_list.call_count == 1


@pytest.mark.parametrize(
    "analyzer_class,recording_class",
    [(Analyzer, Recording), (LargeRecordingAnalyzer, LargeRecording)],
)
@pytest.mark.parametrize("lat,lon", [(35, -120), (0, 12), (52, 0)])
def test_species_filter_belongs_to_each_recording(analyzer_class, recording_class, lat, lon):
    path = os.path.join(os.path.dirname(__file__), "test_files/soundscape.wav")
    analyzer = analyzer_class()
    analyzer.labels = ["A_Alpha", "B_Beta"]
    located = recording_class(analyzer, path, lat=lat, lon=lon)
    unlocated = recording_class(analyzer, path)

    with patch.object(analyzer, "predict", return_value=[[0.9, 0.8]]), patch.object(
        analyzer, "return_predicted_species_list", return_value=["A_Alpha"]
    ):
        located.analyze()
        assert {d["label"] for d in located.detections} == {"A_Alpha"}
        unlocated.analyze()

    assert {d["label"] for d in unlocated.detections} == {"A_Alpha", "B_Beta"}
    assert {d["label"] for d in located.detections} == {"A_Alpha"}


def test_sensitivity_stored_correctly():
    # Verify the sensitivity transformation matches BirdNET-Analyzer's formula.
    # analyze.py line 490: cfg.SIGMOID_SENSITIVITY = max(0.5, min(1.0 - (sensitivity - 1.0), 1.5))
    analyzer = Analyzer()
    input_path = os.path.join(os.path.dirname(__file__), "test_files/soundscape.wav")

    assert Recording(analyzer, input_path, sensitivity=1.0).sensitivity == 1.0
    assert Recording(analyzer, input_path, sensitivity=1.5).sensitivity == 0.5
    assert Recording(analyzer, input_path, sensitivity=0.5).sensitivity == 1.5


def test_sensitivity_affects_detections():
    # Higher sensitivity values should produce more detections (Issue #132).
    input_path = os.path.join(os.path.dirname(__file__), "test_files/soundscape.wav")
    analyzer = Analyzer()

    recording_low = Recording(analyzer, input_path, min_conf=0.1, sensitivity=0.75)
    recording_low.analyze()

    recording_default = Recording(analyzer, input_path, min_conf=0.1, sensitivity=1.0)
    recording_default.analyze()

    recording_high = Recording(analyzer, input_path, min_conf=0.1, sensitivity=1.5)
    recording_high.analyze()

    assert len(recording_high.detections) > len(recording_default.detections)
    assert len(recording_default.detections) > len(recording_low.detections)


def test_filter_threshold_affects_species_list():
    # A lower filter_threshold should include more species in the location-based list (Issue #132).
    input_path = os.path.join(os.path.dirname(__file__), "test_files/soundscape.wav")
    lon, lat, week_48 = -120.7463, 35.4244, 18
    analyzer = Analyzer()

    recording_low = Recording(
        analyzer, input_path, lat=lat, lon=lon, week_48=week_48, filter_threshold=0.01
    )
    recording_low.analyze()
    count_low = len(analyzer.custom_species_list)

    recording_high = Recording(
        analyzer, input_path, lat=lat, lon=lon, week_48=week_48, filter_threshold=0.5
    )
    recording_high.analyze()
    count_high = len(analyzer.custom_species_list)

    assert count_low > count_high


def test_filter_threshold_cache_keyed_separately():
    # Different filter_threshold values for the same location/week must produce separate cache entries (Issue #132).
    input_path = os.path.join(os.path.dirname(__file__), "test_files/soundscape.wav")
    lon, lat, week_48 = -120.7463, 35.4244, 18
    analyzer = Analyzer()

    with patch.object(
        analyzer,
        "return_predicted_species_list",
        wraps=analyzer.return_predicted_species_list,
    ) as wrapped:
        r1 = Recording(
            analyzer, input_path, lat=lat, lon=lon, week_48=week_48, filter_threshold=0.01
        )
        r1.analyze()

        r2 = Recording(
            analyzer, input_path, lat=lat, lon=lon, week_48=week_48, filter_threshold=0.5
        )
        r2.analyze()

        # Each distinct threshold should trigger a separate species list generation.
        assert wrapped.call_count == 2
        assert len(analyzer.cached_species_lists) == 2

        # A third recording reusing an existing threshold should hit the cache.
        r3 = Recording(
            analyzer, input_path, lat=lat, lon=lon, week_48=week_48, filter_threshold=0.01
        )
        r3.analyze()
        assert wrapped.call_count == 2
