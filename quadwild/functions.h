#ifndef FUNCTIONS_H
#define FUNCTIONS_H

#include <triangle_mesh_type.h>
#include <mesh_manager.h>
#include <vcg/space/box3.h>
#include <tracing/mesh_type.h>

#include <load_save.h>
#include <mesh_types.h>
#include <smooth_mesh.h>
#include <quad_from_patches.h>
#include <quad_mesh_tracer.h>

struct Parameters {
    Parameters() :
        remesh(true),
        sharpAngle(35),
        alpha(0.02),
        scaleFact(1),
        alpha_curv(0.3),
        crease_angle(25),
        hasFeature(false),
        hasField(false),
        keepBorder(false),
        fixFeatureBorders(false),
        patchSmooth(-1),
        traceMinVal(-1),
        traceMaxVal(-1),
        traceCClark(-1),
        traceDrift(-1),
        traceSampleRatio(-1),
        traceFinalRemoval(-1),
        tracePreRemove(-1),
        traceMaxPatchSide(-1)
    {

    }

    bool remesh;
    // Randvertices beim Remeshing festhalten. Ohne das zieht
    // collapseSurvivingMicroEdges ein Viertel des Randes ins Innere --
    // gemessen 72 von 293 Randvertices, bis zu 0.91 Kantenlaengen
    // daneben, mittlerer Randknick 5.0 -> 15.9 Grad.
    bool keepBorder;
    // Featurelinien beim Glaetten der Patchraender festhalten. Die
    // Glaettung fasst sonst alle Patchraender an, Featurekanten
    // eingeschlossen.
    bool fixFeatureBorders;
    // Schritte der Patchrand-Glaettung im Tracer; -1 laesst den fest
    // verdrahteten Wert 10 stehen.
    int patchSmooth;
    // Tracing-Parameter: sie entscheiden die Patch-AUFTEILUNG, die danach
    // unveraenderlich ist. -1 laesst den fest verdrahteten Wert stehen.
    int traceMinVal;        // kleinste erlaubte Zahl Patchecken (fest 3)
    int traceMaxVal;        // groesste erlaubte Zahl Patchecken (fest 5)
    float traceCClark;      // Catmull-Clark-Tauglichkeitsschwelle (fest 1)
    float traceDrift;       // erlaubte Abweichung vom Feld (fest 100)
    float traceSampleRatio; // Dichte der Kandidaten-Emitter (fest 0.01)
    // Pfad-Entfernung im Tracer (beide fest an). -1 laesst sie an.
    int traceFinalRemoval;
    // groesste Patchseite beim Entfernen von Pfaden (Netzeinheiten), -1 aus
    float traceMaxPatchSide;
    int tracePreRemove;
    float sharpAngle;
    float alpha;
    float scaleFact;
    // Gewicht des Kruemmungsterms in der Kreuzfeld-Glaettung (siehe
    // vcg::tri::FieldSmoother::SmoothParam::alpha_curv): 0 = Feld nur
    // ueber Nachbarschaftsglaettung/Feature-Ausrichtung, kein direkter
    // Kruemmungseinfluss; groesser = staerker an der Hauptkruemmungs-
    // richtung ausgerichtet, auf Kosten der Glattheit. War vorher fest
    // auf 0.3 verdrahtet (quadwild/functions.cpp).
    float alpha_curv;
    // Diederwinkel-Schwelle, unterhalb derer der Remesher markierte
    // Feature-Kanten nachtraeglich wieder verwirft. Vorgegebene glatte
    // Linien (.sharp) haben Winkel 0 und ueberleben nur mit 0 hier.
    float crease_angle;
    bool hasFeature;
    bool hasField;
};

void remeshAndField(
        FieldTriMesh& trimesh,
        const Parameters& parameters,
        const std::string& meshFilename,
        const std::string& sharpFilename,
        const std::string& fieldFilename);

void quadrangulate(
        const std::string& path,
        TriangleMesh& trimeshToQuadrangulate,
        PolyMesh& quadmesh,
        std::vector<std::vector<size_t>>& trimeshPartitions,
        std::vector<std::vector<size_t>>& trimeshCorners,
        std::vector<std::pair<size_t,size_t>>& trimeshFeatures,
        std::vector<size_t>& trimeshFeaturesC,
        std::vector<std::vector<size_t>> quadmeshPartitions,
        std::vector<std::vector<size_t>> quadmeshCorners,
        std::vector<int> ilpResult,
        const Parameters& parameters);

typename TriangleMesh::ScalarType avgEdge(const TriangleMesh& trimesh);
bool loadConfigFile(const std::string& filename, Parameters& parameters);

#include "functions.cpp"

#endif // FUNCTIONS_H
