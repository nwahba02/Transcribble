//
//  SignUpView.swift
//  petography
//
//  Created by Arpi Mangasaryan on 9/13/24.
//

import SwiftUI

struct SignUpView: View {
    var body: some View {
        VStack {
            Text("Sign Up")
                .font(.largeTitle)
                .fontWeight(.bold)
                .padding()
            
            // Add more content for the sign-up page here
            Spacer()
        }
        .navigationTitle("Sign Up")
    }
}

struct SignUpView_Previews: PreviewProvider {
    static var previews: some View {
        SignUpView()
    }
}

