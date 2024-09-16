import SwiftUI

struct ContentView: View {
    var body: some View {
        VStack{
            
                FeedView(posts: samplePosts)
            HStack{
                Spacer()
                Button(action: {
                    //Home button
                }) {
                    Image(systemName: "house")
                        .font(.title)
                        .foregroundColor(.pink)
                }
                Spacer()
                                
                
                Button(action: {
                    // Action to Add Post
                }) {
                    Image(systemName: "plus.circle.fill")
                        .font(.title)
                        .foregroundColor(.pink)
                }
                Spacer()
                Button(action: {
                    // Navigate to "Account"
                }) {
                    Image(systemName: "dog.circle")
                        .font(.title)
                        .foregroundColor(.pink)
                }
                
                Spacer()
                
                Button(action: {
                    //Navigate to AI chatbot "Sparky"
                }) {
                    Image(systemName: "bubble.right")
                        .font(.title)
                        .foregroundColor(.pink)
                }
                Spacer()
            }
            
        }
        
    }
}

struct ContentView_Previews: PreviewProvider {
    static var previews: some View {
        ContentView()
    }
}
