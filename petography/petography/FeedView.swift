import SwiftUI

struct PetPost: Identifiable {
    let id = UUID()
    let imageName: String
    let caption: String
}

let samplePosts = [
    PetPost(imageName: "dog1", caption: "My fluffy dog! 🐕"),
    PetPost(imageName: "cat1", caption: "Just adopted this cutie! 🐱"),
    PetPost(imageName: "dog2", caption: "Walks are the best! 🐶"),
    PetPost(imageName: "cat2", caption: "My beautiful cat! 😺")
]

struct FeedView: View {
    let posts: [PetPost]

    var body: some View {
        NavigationView {
            List(posts) { post in
                VStack(alignment: .leading) {
                    Image(post.imageName)
                        .resizable()
                        .aspectRatio(contentMode: .fit)
                        .cornerRadius(10)
                    
                    Text(post.caption)
                        .font(.subheadline)
                        .padding(.top, 5)
                }
                .padding()
            }
            .navigationTitle("Pet Feed")
        }
    }
}

struct FeedView_Previews: PreviewProvider {
    static var previews: some View {
        FeedView(posts: samplePosts)
    }
}
