/*

    Fragment shader for PA4

    :author: micou(Zezhou Sun), Daniel Scrivener
    :version: 2025.11.12

*/

#version 330 core

// if you change either of these, make sure you update GLProgram.py!
#define MAX_LIGHT_NUM 20
#define MAX_MATERIAL_NUM 20

struct Material {
    vec4 ambient;
    vec4 diffuse;
    vec4 specular;
    float highlight;
};

struct Light{
    vec3 position;
    vec4 color;
    
    bool infiniteOn;
    vec3 infiniteDirection;
    
    bool spotOn;
    vec3 spotDirection;
    vec3 spotRadialFactor;
    float spotAngleLimit;
};

in vec3 vPos;
in vec3 vColor;
smooth in vec3 vNormal;
in vec2 vTexture;
// TODO 7: Receive TBN matrix for normal mapping
in mat3 vTBN;

uniform int renderingFlag;
uniform sampler2D textureImage;
// TODO 7: Normal map texture
uniform sampler2D normalMap;
uniform bool useNormalMap;

uniform vec3 viewPosition;
uniform Material material;
uniform Light light[MAX_LIGHT_NUM];
uniform vec3 sceneAmbient;

// TODO 4: Lighting component toggles
uniform bool ambientOn;
uniform bool diffuseOn;
uniform bool specularOn;

uniform bool imageFlag;
uniform vec3 iResolution;
uniform vec3 iMouse;
uniform float iTime;
out vec4 FragColor;

void mainImage( out vec4 fragColor, in vec2 fragCoord )
{
    ////////// BONUS Course Extra Credit Assignment: SDF visualization and more
    // Requirements:
    //        Implement your advanced rendering techniques in the Fragment shader, 
    //        such as Signed Distance Field (SDF) visualization. Check description for more details.
    vec3 col = vec3(0.0, 0.8, 0.6);
    fragColor = vec4(col,1.0);
}

void main()
{
    if (imageFlag){
        mainImage(FragColor, gl_FragCoord.xy);
        return;
    }

    // These three lines are meaningless, they're just here to prevent GLSL
    // from optimizing out our attributes
    vec4 placeHolder = vec4(vPos+vColor+vNormal+vec3(vTexture, 1), 0);
    FragColor = -1 * abs(placeHolder);
    FragColor = clamp(FragColor, 0, 1);
    
    vec4 results[8];
    for(int i=0; i<8; i+=1)
        results[i]=vec4(0.0);
    int ri=0;
    
    ////////// BONUS 7: Normal Mapping
    // Requirements:
    //   1. Perform the same steps as Texture Mapping above, except that instead of using the image for vertex 
    //   color, the image is used to modify the normals.
    //   2. Use the input normal map ("./assets/normalmap.jpg") on both the sphere and the torus.
    
    // Reserved for illumination rendering, routing name is "lighting" or "illumination"
    if ((renderingFlag >> 0 & 0x1) == 1){
        ////////// TODO 3: Illuminate your meshes
        // Requirements:
        //   Use the illumination equations we learned in the lecture to implement components for Diffuse,
        //   Specular, and Ambient. You'll implement the missing part in the Fragment shader source code.
        //   This part will be implemented in OpenGL Shading Language. Your code should iterate through
        //   all lights in the Light array.
        //
        // Illumination Model from Lecture:
        // I = I_amb + Σ[I_l,diff + I_l,spec] over all lights l
        //
        // Ambient:  I_amb = k_a * I_a
        // Diffuse:  I_l,diff = k_d * I_l * (N·L)    when N·L > 0, else 0
        // Specular: I_l,spec = k_s * I_l * (V·R)^ns when V·R > 0 and N·L > 0, else 0
        // Reflection: R = 2(N·L)N - L

        // TODO 7: Sample normal map and transform to world space
        vec3 N;
        if (useNormalMap) {
            // Sample normal map (values are in [0,1] range)
            vec3 normalMapSample = texture(normalMap, vTexture).rgb;
            // Transform from [0,1] to [-1,1] range
            normalMapSample = normalize(normalMapSample * 2.0 - 1.0);
            // Transform from tangent space to world space using TBN matrix
            N = normalize(vTBN * normalMapSample);
        } else {
            // Use vertex normal
            N = normalize(vNormal);
        }

        // Calculate view direction (from fragment to camera)
        vec3 V = normalize(viewPosition - vPos);

        // Ambient component: I_amb = k_a * I_a
        // k_a = material.ambient, I_a = sceneAmbient
        vec3 I_amb = vec3(0.0);
        if (ambientOn) {
            I_amb = material.ambient.rgb * sceneAmbient;
        }

        // Initialize diffuse and specular accumulation
        vec3 I_diff_total = vec3(0.0);
        vec3 I_spec_total = vec3(0.0);

        // Iterate through all lights
        for (int i = 0; i < MAX_LIGHT_NUM; i++) {
            // Skip if light has no color (disabled)
            if (length(light[i].color.rgb) == 0.0) {
                continue;
            }

            ////////// TODO 4: Set up lights
            // Requirements:
            //   * Use the Light struct which is defined above and the provided Light class to implement
            //   illumination equations for 3 different light sources: Point light, Infinite light,
            //   Spotlight with radial and angular attenuation

            // Calculate light direction L
            vec3 L;
            float f_att = 1.0;  // attenuation factor

            if (light[i].infiniteOn) {
                // Infinitely Distant Light Source (Directional Light)
                // L is constant everywhere, does not depend on surface position
                // Light rays are parallel
                L = normalize(-light[i].infiniteDirection);
                f_att = 1.0;  // No attenuation for infinite lights
            } else {
                // Point Light Source
                // L = (P_l - P_s) / ||P_l - P_s||
                vec3 lightVector = light[i].position - vPos;
                float distance = length(lightVector);
                L = normalize(lightVector);

                if (light[i].spotOn) {
                    // Spotlight with angular and radial attenuation
                    vec3 spotDir = normalize(light[i].spotDirection);
                    float theta = acos(dot(-L, spotDir));

                    if (theta > light[i].spotAngleLimit) {
                        // Outside spotlight cone
                        f_att = 0.0;
                    } else {
                        // Angular attenuation (linear falloff from center to edge)
                        float angularAtt = 1.0 - (theta / light[i].spotAngleLimit);

                        // Radial attenuation: f_radial(d_l) = 1 / (a_0 + a_1*d_l + a_2*d_l²)
                        float radialAtt = 1.0;
                        if (length(light[i].spotRadialFactor) > 0.001) {
                            float denom = light[i].spotRadialFactor.x +
                                         light[i].spotRadialFactor.y * distance +
                                         light[i].spotRadialFactor.z * distance * distance;
                            if (denom > 0.0) {
                                radialAtt = 1.0 / denom;
                            }
                        }

                        f_att = angularAtt * radialAtt;
                    }
                } else {
                    // Regular point light (no attenuation in basic model)
                    f_att = 1.0;
                }
            }

            // Calculate N·L
            float NdotL = dot(N, L);

            // Diffuse component: I_l,diff = k_d * I_l * (N·L)
            // Only contribute if N·L > 0 (surface faces light)
            if (diffuseOn && NdotL > 0.0) {
                vec3 I_l_diff = material.diffuse.rgb * light[i].color.rgb * NdotL * f_att;
                I_diff_total += I_l_diff;
            }

            // Specular component: I_l,spec = k_s * I_l * (V·R)^n_s
            // Only contribute if surface faces light (N·L > 0) and view sees reflection (V·R > 0)
            if (specularOn && NdotL > 0.0) {
                // Calculate reflection vector: R = 2(N·L)N - L
                vec3 R = 2.0 * NdotL * N - L;

                float VdotR = dot(V, R);
                if (VdotR > 0.0) {
                    vec3 I_l_spec = material.specular.rgb * light[i].color.rgb * pow(VdotR, material.highlight) * f_att;
                    I_spec_total += I_l_spec;
                }
            }
        }

        // Combined Illumination: I = I_amb + Σ[I_l,diff + I_l,spec]
        vec3 I = I_amb + I_diff_total + I_spec_total;

        // Output final color (no clamping per user requirement)
        vec4 result = vec4(I, 1.0);

        results[ri] = result;
        ri+=1;
    }
    
    // Reserved for rendering with vertex color, routing name is "vertex"
    if ((renderingFlag >> 1 & 0x1) == 1){
        results[ri] = vec4(vColor, 1.0);
        ri+=1;
    }
    
    // Reserved for rendering with fixed color, routing name is "pure"
    if ((renderingFlag >> 2 & 0x1) == 1){
        results[ri] = vec4(0.5, 0.5, 0.5, 1.0);
        ri+=1;
    }
    
    // Reserved for normal rendering, routing name is "normal"
    if ((renderingFlag >> 3 & 0x1) == 1){

        ////////// TODO 2: Set Normal Rendering
        // Requirements:
        //   As a visual debugging mode, you'll implement a rendering mode that visualizes the vertex normals
        //   with color information. In Fragment Shader, use the vertex normal as the vertex color
        //   (i.e. the rgb values come from the xyz components of the normal). The value for each dimension in
        //   vertex normal will be in the range -1 to 1. You will need to offset and rescale them to the
        //   range 0 to 1.

        // Convert normal from [-1, 1] to [0, 1] range for RGB
        vec3 normalColor = (vNormal + 1.0) / 2.0;
        results[ri] = vec4(normalColor, 1.0);
        ri+=1;
    }
    
    // Reserved for artist rendering, routing name is "artist"
    if ((renderingFlag >> 5 & 0x1) == 1){
        // unused 
        results[ri] = vec4(0.5, 0.5, 0.5, 1.0);
        ri+=1;
    }
    
    // Reserved for some customized rendering, routing name is "custom"
    if ((renderingFlag >> 6 & 0x1) == 1){
        results[ri] = vec4(0.5, 0.5, 0.5, 1.0);
        ri+=1;
    }
    
    // Reserved for texture mapping, get point color from texture image and texture coordinates
    // Routing name is "texture"
    if ((renderingFlag >> 8 & 0x1) == 1){
        results[ri] = texture(textureImage, vTexture);
        ri+=1;
    }
    
    // Mix all results in results array
    vec4 outputResult=vec4(0.0);
    for(int i=0; i<ri; i++){
        outputResult += results[i]/ri;
    }
    FragColor = outputResult;
}