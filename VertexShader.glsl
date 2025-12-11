/*

    Vertex shader for PA4

    :author: micou(Zezhou Sun), Daniel Scrivener
    :version: 2025.11.12

*/

#version 330 core
in vec3 aPos;
in vec3 aNormal;
in vec3 aColor;
in vec2 aTexture;
// TODO 7: Add tangent and bitangent inputs for normal mapping
in vec3 aTangent;
in vec3 aBitangent;

out vec3 vPos;
out vec3 vColor;
smooth out vec3 vNormal;
out vec2 vTexture;
out int materialIndex;
// TODO 7: Pass TBN matrix components to fragment shader
out mat3 vTBN;

uniform mat4 projection;
uniform mat4 view;
uniform mat4 model;

uniform bool imageFlag;

void main()
{
    if (! imageFlag){
        gl_Position = projection * view * model * vec4(aPos, 1.0);
        vPos = vec3(model * vec4(aPos, 1.0));
        vColor = aColor;

        // Transform normal, tangent, and bitangent to world space
        mat3 normalMatrix = transpose(inverse(mat3(model)));
        vec3 T = normalize(normalMatrix * aTangent);
        vec3 B = normalize(normalMatrix * aBitangent);
        vec3 N = normalize(normalMatrix * aNormal);

        // Build TBN matrix for tangent space to world space transformation
        vTBN = mat3(T, B, N);
        vNormal = N;
        vTexture = aTexture;
    }
    else {
        float x = -1.0 + float((gl_VertexID & 1) << 2);
        float y = -1.0 + float((gl_VertexID & 2) << 1);
        gl_Position = vec4(x, y, 0, 1);
    }
}